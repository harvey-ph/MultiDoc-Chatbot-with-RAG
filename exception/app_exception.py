"""
This module is responsible for custom exception handling.
"""

import sys
import traceback
from typing import Optional, Any, cast

class DocumentPortalException(Exception):
    """
    This class wraps a standard exception to capture and format rich context,
    including the precise file, line number and a full traceback.

    Attributes:
        file_name (str): The name of the file where the error occurred.
        line_no (int): The line number in the file where the error occurred.
        error_message (str): The normalized error message.
        traceback_str (str): The full and formatted traceback if available.
    """

    def __init__(self, error_message: Any, error_details: Optional[object] = None):
        """
        Initializes the DocumentPortalException instance.

        Args:
            error_message (Any): The error message or exception object.
            error_details (Optional[object]): An object containing exception details.
                Can be an exception object, the 'sys' module, or None to capture the current context.
        """
        # Normalize error message to ensure it is a string.
        norm_message = str(error_message)

        # Resolve exception info (type, value, traceback) from details.
        exc_type = exc_value = exc_tb = None
        
        if error_details is None:
            # Capture info about the current exception being handled if any.
            exc_type, exc_value, exc_tb = sys.exc_info()
        elif isinstance(error_details, BaseException):
            # If an exception object is passed, extract its details.
            exc_type = type(error_details)
            exc_value = error_details
            exc_tb = error_details.__traceback__
        elif hasattr(error_details, "exc_info"):
            # Flexible check for objects that behave like 'sys' module inside an except block.
            exc_info_obj = cast(sys, error_details)
            exc_type, exc_value, exc_tb = exc_info_obj.exc_info()

        # --- Location and Traceback Capture Logic ---

        if exc_tb:
            # CASE 1: Wrapping an existing, caught exception (exc_tb is available).
            
            # Format the full traceback string from the wrapped exception.
            self.traceback_str = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))

            # Determine the location of the CURRENT raise call using the current stack
            # which shows the file/line where this custom exception was raised.
            current_stack = traceback.extract_stack()
            
            # Get the exact frame
            if len(current_stack) >= 2:
                # Get the frame where DocumentPortalException was instantiated.
                raise_frame = current_stack[-2]
                self.file_name = raise_frame.filename
                self.line_no = raise_frame.lineno
            else:
                # Fallback: If stack extraction fails, use the last frame of the wrapped exception for location.
                last_tb = exc_tb
                while last_tb and last_tb.tb_next:
                    last_tb = last_tb.tb_next
                self.file_name = last_tb.tb_frame.f_code.co_filename if last_tb else "Unknown"
                self.line_no = last_tb.tb_lineno if last_tb else 0

        else:
            # CASE 2: The exception is newly raised. This logic is used when the exception
            # is raised directly, not wrapped inside an 'except' block.
            current_stack = traceback.extract_stack()
            
            # The 'raise' statement is typically in the frame just before this __init__ call.
            if len(current_stack) >= 2:
                # Get the frame where DocumentPortalException was instantiated.
                raise_frame = current_stack[-2]
                self.file_name = raise_frame.filename
                self.line_no = raise_frame.lineno
                
                # Format the stack leading up to the 'raise' statement.
                stack_list = traceback.format_list(current_stack[:-1]) # Exclude this __init__ frame
                self.traceback_str = "Traceback (most recent call last):\n" + "".join(stack_list)
            else:
                # Fallback if stack info is too short.
                self.file_name = "Unknown"
                self.line_no = 0
                self.traceback_str = "No traceable stack available."

        self.error_message = norm_message

        # Initialize the parent Exception with the detailed string message.
        super().__init__(self.__str__())

    def __str__(self):
        """
        Return a clean, readable error summary for logging.
        """
        base = f"Error in [{self.file_name}:{self.line_no}] - {self.error_message}"
        # We only append the full traceback if it contains real frames
        if self.traceback_str and len(self.traceback_str.splitlines()) > 1:
            return f"{base}\nTraceback:\n{self.traceback_str}"
        else:
            return base

    def __repr__(self):
        """
        Return an unambiguous representation of the exception.
        """
        return f"DocumentPortalException(file={self.file_name!r}, line={self.line_no}, message={self.error_message!r})"
