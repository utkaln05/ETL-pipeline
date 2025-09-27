from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.http.hooks.http import HttpHook
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.decorators import task
import json

latitude = '19.0760'
longitude = '72.8777'

postgres_conn_id = 'postgres'
http_conn_id = 'open-meteo'

default_args = {
    'owner': 'airflow',
    'start_date': datetime.now() - timedelta(days=1),
}

with DAG(
    dag_id='etlweather',
    default_args=default_args,
    schedule='@daily',   # <-- updated
    catchup=False
) as dag:

    @task
    def extract():
        http = HttpHook(method='GET', http_conn_id=http_conn_id)
        endpoint = f'/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true'
        response = http.run(endpoint)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to fetch data: {response.status_code}")

    @task
    def transform(data: dict) -> dict:
        current_weather = data.get('current_weather') or {}
        time_val = None
        time_str = current_weather.get('time')
        if time_str:
            try:
                time_val = datetime.fromisoformat(time_str)
            except Exception:
                time_val = time_str
        return {
            'temperature': current_weather.get('temperature'),
            'windspeed': current_weather.get('windspeed'),
            'winddirection': current_weather.get('winddirection'),
            'weathercode': current_weather.get('weathercode'),
            'time': time_val,
        }

    @task
    def load(data: dict):
        pg_hook = PostgresHook(postgres_conn_id=postgres_conn_id)
        conn = pg_hook.get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS weather (
                id SERIAL PRIMARY KEY,
                temperature FLOAT,
                windspeed FLOAT,
                winddirection FLOAT,
                weathercode INT,
                time TIMESTAMP
            )
        """)
        insert_query = """
            INSERT INTO weather (temperature, windspeed, winddirection, weathercode, time)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (
            data.get('temperature'),
            data.get('windspeed'),
            data.get('winddirection'),
            data.get('weathercode'),
            data.get('time'),
        ))
        conn.commit()
        cursor.close()

    weather = extract()
    transformed = transform(weather)
    load(transformed)
