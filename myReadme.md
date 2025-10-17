## to install python3.12 and 3.13 in ubuntu
sudo apt install -y python3.12 python3.12-venv python3.12-dev
sudo apt install -y python3.13 python3.13-venv python3.13-dev

## to install fastapi 

pip install "fastapi[standard]"

## then create main.py and run
fastapi dev main.py

uvicorn main:app --reload