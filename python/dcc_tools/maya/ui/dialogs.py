"""Dialog utilities for Maya UI."""
from typing import Optional

import maya.cmds as cmds


def show_error(message: str, title: str = "Error") -> None:
    """Show error dialog with consistent styling.
    
    Args:
        message: Error message to display
        title: Dialog title
    """
    cmds.confirmDialog(
        title=title,
        message=message,
        button=['OK'],
        icon='critical'
    )

    cmds.warning(message)


def show_success(message: str, title: str = "Success") -> None:
    """Show success dialog with consistent styling.
    
    Args:
        message: Success message to display
        title: Dialog title
    """
    print(message)

    cmds.confirmDialog(
        title=title,
        message=message,
        button=['OK'],
        icon='information'
    )


def show_info(message: str, title: str = "Info") -> None:
    """Show info dialog with consistent styling.
    
    Args:
        message: Info message to display
        title: Dialog title
    """
    print(message)

    cmds.confirmDialog(
        title=title,
        message=message,
        button=['OK'],
        icon='information'
    )


def show_confirm(
    message: str,
    title: str = 'Confirm',
    ok_button: str = 'OK',
    cancel_button: str = 'Cancel'
) -> bool:
    """Show confirmation dialog.
    
    Args:
        message: Message to display
        title: Dialog title
        ok_button: Text for OK button
        cancel_button: Text for cancel button
    
    Returns:
        True if OK was pressed, False if Cancel
    """
    result = cmds.confirmDialog(
        title=title,
        message=message,
        button=[ok_button, cancel_button],
        defaultButton=ok_button,
        cancelButton=cancel_button,
        dismissString=cancel_button
    )
    return result == ok_button


def prompt_text(
    message: str,
    title: str = 'Input',
    default_text: str = '',
    ok_button: str = 'OK',
    cancel_button: str = 'Cancel'
) -> Optional[str]:
    """Show text input prompt dialog.
    
    Args:
        message: Prompt message
        title: Dialog title
        default_text: Default text in input field
        ok_button: Text for OK button
        cancel_button: Text for cancel button
    
    Returns:
        User input text if OK pressed, None if cancelled
    """
    result = cmds.promptDialog(
        title=title,
        message=message,
        text=default_text,
        button=[ok_button, cancel_button],
        defaultButton=ok_button,
        cancelButton=cancel_button,
        dismissString=cancel_button
    )
    
    if result == ok_button:
        return cmds.promptDialog(query=True, text=True)
    return None
