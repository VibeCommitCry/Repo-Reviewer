FROM python:3.14

WORKDIR /app

COPY reviewer/requirements.txt reviewer/requirements.txt
RUN pip install --no-cache-dir -r reviewer/requirements.txt

COPY reviewer/requirements.txt reviewer/requirements-dev.txt reviewer/
RUN pip install --no-cache-dir -r reviewer/requirements-dev.txt

COPY reviewer/ reviewer/

# CMD ["python", "-m", "reviewer"]
CMD ["bash"]
