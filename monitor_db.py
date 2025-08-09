#!/usr/bin/env python3
import sqlite3
import time
import os

DB_PATH = "webfingerprint.db"
REFRESH_SECONDS = 1

def get_latest_traces(limit=5):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, website, timestamp 
        FROM fingerprints 
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (limit,))
    results = cursor.fetchall()
    conn.close()
    return results

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

while True:
    clear_screen()
    print("=== Real-Time Database Monitor ===")
    print(f"Checking {DB_PATH} every {REFRESH_SECONDS} second(s)\n")
    
    traces = get_latest_traces()
    for row in traces:
        print(f"ID: {row[0]} | Site: {row[1]} | Time: {row[2]}")
    
    time.sleep(REFRESH_SECONDS)