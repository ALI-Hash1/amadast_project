import redis
import sqlite3
import os
import json
import time

redis_client = redis.Redis(host='localhost', port=6379, db=0)
QUEUE_NAME = 'eitaa_queue'
DB_NAME = 'eitaa_products.db'
JSON_FOLDER_PATH = './json_files'


def push_files_to_redis():
    """
        Iterates through JSON files in the local directory and pushes their content to a Redis queue.
    """
    print(f"start sending files to Redis queue({QUEUE_NAME})...")

    if not os.path.exists(JSON_FOLDER_PATH):
        print("the specified folder was not found.")
        return

    count = 0

    for filename in os.listdir(JSON_FOLDER_PATH):
        if filename.endswith(".json"):
            file_path = os.path.join(JSON_FOLDER_PATH, filename)

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    if 'id' in data:
                        json_string = json.dumps(data)

                        redis_client.lpush(QUEUE_NAME, json_string)
                        count += 1
                        print(f" file {filename} was added to the queue.")
                    else:
                        print(f" file {filename} did not have a valid structure (missing id).")

            except Exception as e:
                print(f"error in processing file {filename}: {e}")

    print(f"\n end of operation. {count} items were stored in the Redis queue.")


def init_db():
    """
        Initializes the SQLite database and creates the required table structure.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            message TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn


def process_queue():
    print("listening to the Redis queue for storing into SQLite...")

    conn = init_db()
    cursor = conn.cursor()

    while True:
        try:
            item = redis_client.brpop(QUEUE_NAME, timeout=10)

            if item:

                raw_data = item[1].decode('utf-8')
                post_json = json.loads(raw_data)

                post_id = post_json.get('id')
                message = post_json.get('message')
                image_url = post_json.get('image_url')

                print(f"retrieving post {post_id} from queue...")

                try:
                    cursor.execute('''
                        INSERT OR IGNORE INTO posts (id, message, image_url)
                        VALUES (?, ?, ?)
                    ''', (post_id, message, image_url))

                    conn.commit()
                    print("stored in the database.")

                except sqlite3.Error as e:
                    print(f"database error: {e}")
            else:
                print("the queue is empty, waiting for new data...")

        except KeyboardInterrupt:
            print("\n program stopped by user.")
            break
        except Exception as e:
            print(f" program terminated by user.")
            time.sleep(1)

    conn.close()

# push_files_to_redis()
# init_db()
# process_queue()
