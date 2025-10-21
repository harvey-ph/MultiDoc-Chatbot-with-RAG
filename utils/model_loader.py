"""
This module is responsible for loading and configuring LLMs and embedding models.
"""

import os
import sys
import json
from dotenv import load_dotenv
from utils.config_loader import load_config
from logger import GLOBAL_LOGGER as log
from exception.app_exception import DocumentPortalException
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from llama_cpp import Llama

class APIKeyManager:
    """
    Manages and validates API keys from environment variables.
    """

    REQUIRED_KEYS = ["GOOGLE_API_KEY", "HUGGINGFACE_API_KEY"]

    def __init__(self):
        """
        Initializes the manager, loading keys from environment.
        """

        self.api_keys = {}

        for key in self.REQUIRED_KEYS:
            if not self.api_keys.get(key):
                env_val = os.getenv(key)
                if env_val:
                    self.api_keys[key] = env_val
                    log.info(f"Loaded API key for {key} from environment variable")

        # Final check for missing keys.
        missing = [k for k in self.REQUIRED_KEYS if not self.api_keys.get(k)]
        if missing:
            log.error(f"Missing required API keys: {', '.join(missing)}")
            raise DocumentPortalException(f"Missing required API keys: {', '.join(missing)}", sys)
        
        # Log initialization with redacted keys for security.
        log.info("API key manager initialized", keys={k: v [:6] + "..." for k, v in self.api_keys.items()})

    def get(self, key: str) -> str:
        """
        Retrieves a specific API key.

        Args:
            key: The name of the API key to retrieve.

        Returns:
            The API key string.

        Raises:
            KeyError: If the requested API key is not loaded.
        """

        val = self.api_keys.get(key)
        if not val:
            raise KeyError(f"API key for {key} is missing")
        return val

class ModelLoader:
    """
    Loads embedding models and LLMs based on config and environment.
    """
    def __init__(self):
        """
        Initializes the loader, sets up environment and config.
        """
            
        self.running_mode = os.getenv("ENV", "local").lower()

        if self.running_mode != "production":
            load_dotenv()
            log.info("Running in LOCAL mode...")
        else:
            # In production, .env files are typically not used.
            # Environment variables are set directly in the deployment.
            # load_dotenv()
            log.info("Running in PRODUCTION mode...")
        
        self.api_key_manager = APIKeyManager()
        self.provider = os.getenv("LLM_PROVIDER", "google").lower()
        self.config = load_config()

        log.info("YAML config loaded", config_keys=list(self.config.keys()))

    def load_embedding_model(self):
        """
        Load and return the appropriate embedding model based on config.
        * Qwen 3 Embedding for local and Google's embedding model for production.

        Raises:
            DocumentPortalException: If the model fails to load.

        Returns:
            An instance of an embedding model.
        """
        try:
            embedding_model_info = self.config[self.running_mode]["embedding_model"]   
            log.info("Loading embedding model", model=embedding_model_info.get("model_name"))

            if self.running_mode == "local":
                embed_model_kwargs = {
                    "device": "cuda"
                }
                return HuggingFaceEmbeddings(model_name=embedding_model_info.get("model_name"),
                                             model_kwargs=embed_model_kwargs)
            else:
                if self.provider == "google":
                    return GoogleGenerativeAIEmbeddings(google_api_key=self.api_key_manager.get("GOOGLE_API_KEY"),
                                                model=embedding_model_info[self.provider].get("model_name"))
                else:
                    # Placeholder for other providers
                    raise NotImplementedError(
                        f"Embedding provider '{self.provider}' not supported."
                    )
        except Exception as e:
            log.error("Error loading embedding model", error=str(e))
            raise DocumentPortalException("Failed to load embedding model", sys)

    def load_llm(self):
        """
        Load and return the appropriate LLM based on config.
        * Llama 3 GGUF for local and Google's gemini for production.

        Raises:
            ValueError: If the configured LLM provider is unsupported.

        Returns:
            An instance of an LLM.
        """

        llm_info = self.config[self.running_mode]["llm"]

        if self.running_mode == "local":
            return Llama.from_pretrained(
                repo_id=llm_info.get("repo_id"),
                filename=llm_info.get("model_name"),
                n_gpu_layers=-1
            )
        else:
            if self.provider == "google":
                return ChatGoogleGenerativeAI(
                    google_api_key=self.api_key_manager.get("GOOGLE_API_KEY"),
                    model=llm_info[self.provider].get("model_name"),
                    temperature=llm_info[self.provider].get("temperature"),
                    max_output_tokens=llm_info[self.provider].get("max_output_tokens"),
                )
            else:
                log.error(f"Unsupported LLM provider: {self.provider}")
                raise ValueError(f"Unsupported LLM provider: {self.provider}")
            
if __name__ == "__main__":
    # Main execution block for testing the ModelLoader.
    # Set to "local" or "production" to test different configs.
    test_mode = "local"
    os.environ["ENV"] = test_mode

    model_loader = ModelLoader()

    # Load model
    embedding_model = model_loader.load_embedding_model()
    llm = model_loader.load_llm()

    if test_mode == "local":
        print("Running in LOCAL mode...")

        # Embedding
        embedding_result = embedding_model.embed_query("What is the capital city of England?")
        print("Embedding Result:", embedding_result)

        # LLM
        llm_result = llm(
            "Q: What is the capital city of England? A:",
            max_tokens=2048,
            stop=["Q:", "\n"],
            echo=True
        )
        
        print("LLM Result:", llm_result)

        del llm
    else:
        # Embedding
        embedding_result = embedding_model.embed_query("What is the capital city of England?")
        print("Embedding Result:", embedding_result)

        # LLM
        llm_result = llm.invoke("What is the capital city of England?")
        print("LLM Result:", llm_result)

    
    


    
            
        
        



