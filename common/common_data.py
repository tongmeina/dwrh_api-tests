import datetime

def get_current_datetime ():
    current_datetime = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    return current_datetime

