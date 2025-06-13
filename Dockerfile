FROM python:3.12-slim
WORKDIR /home
COPY requirements.txt src/
RUN pip install --upgrade pip
RUN pip install -r src/requirements.txt
RUN pip install "fastapi[standard]"

COPY src src/
COPY static static/

EXPOSE 5000

CMD ["fastapi", "run", "src/main.py", "--host", "0.0.0.0", "--port", "5000"]
