import os
start_seq="\033[1;92m"
end_seq="\033[0m"

def log(text):
    if(os.getenv("DEBUG")=="True"):
        print(f"  {start_seq}{text}{end_seq}")
