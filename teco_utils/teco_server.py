import sys
import os
import subprocess

dir_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(dir_path)

from teco_utils.comunication_post import send_json

image ='''                
           ██          
          █          
     █████████████     
   ████  █████  ████   
   ████  █████  ████   
    ███████████████   
       ██     ██         
'''

def wakeup_teco():
    try:
        send_json("/control", {"action":"on"})
        return False
    except Exception as e:
        init_path = os.path.abspath(os.path.join(dir_path,".venv/Scripts/python.exe"))
        index_path = os.path.abspath(os.path.join(dir_path,"index.py"))
        subprocess.Popen([
            # "wt",
            init_path, 
            index_path
        ], shell=False, creationflags=subprocess.CREATE_NO_WINDOW)
        print(image)
        print("Teco has woken up")
        return True
        

def sleep_teco():
    try:
        send_json("/control", {"action":"off"})
        return False
    except Exception as e:
        print("Teco goes to sleep")
        return True

def check_teco():
    try:
        send_json("/control", {"action":"on"})
        return True
    except Exception as e:
        return False