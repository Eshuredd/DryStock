FROM drystock-persistence:candidate
COPY backend/app/optimizer.py /var/task/app/optimizer.py
COPY backend/app/engine.py /var/task/app/engine.py
