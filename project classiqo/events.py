import time

def build_help_request(first_name: str, last_name: str) -> dict:
    
    # Create a help request event. this file is stateless and stores nothing

    # Args:
    #    first_name (str): The first name of the student requesting help.
    #     last_name (str): The last name of the student requesting help.

    # Returns:
    #     dict: A dictionary representing the help request event.

    if first_name is None: first_name = ""
    if last_name is None: last_name = ""

    if not isinstance(first_name, str) or not isinstance(last_name, str):
        raise ValueError("First and last name must be strings.")
    
    first_name = first_name.strip()
    last_name = last_name.strip()
    valid_firstname = bool(first_name) and len(first_name) <= 50    
    valid_lastname = bool(last_name) and len(last_name) <= 50
    ts = time.time()

    if not valid_firstname:
        raise ValueError("First name must be non-empty and at most 50 characters long.")
    if not valid_lastname:
        raise ValueError("Last name must be non-empty and at most 50 characters long.")
    
    return {"ts": ts, "first_name": first_name, "last_name": last_name}