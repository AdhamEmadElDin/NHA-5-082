# Container for the Streamlit dashboard:  docker build -t student-dashboard .  &&  docker run -p 8501:8501 student-dashboard
FROM python:3.12-slim
WORKDIR /app
COPY deployment/requirements-deploy.txt /app/requirements-deploy.txt
RUN pip install --no-cache-dir -r requirements-deploy.txt
COPY Streamlit/app.py /app/Streamlit/app.py
COPY Sql/student_performance.db /app/Sql/student_performance.db
COPY Data_cleaning/students_performance_clean.csv /app/Data_cleaning/students_performance_clean.csv
COPY .streamlit /app/.streamlit
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "Streamlit/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
