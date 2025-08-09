#!/usr/bin/env python3
import time
import random
import signal
import sys
import traceback
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from database import Database

# Configuration
WEBSITES = [
    "https://cse.buet.ac.bd/moodle/",
    "https://google.com",
    "https://prothomalo.com"
]
TRACES_PER_SITE = 10
FINGERPRINTING_URL = "http://localhost:5000"
OUTPUT_FILE = "dataset.json"
HEATMAP_DIR = "static/heatmaps"
COLLECTION_TIMEOUT = 30
MAX_RETRIES = 3

# Timing configuration
INITIAL_LOAD_DELAY = 0
ACTION_DELAY = 0
SCROLL_DURATION = 1
WEBSITE_VIEW_TIME = 3

class FingerprintCollector:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.running = True
        self.db = Database(WEBSITES)
        signal.signal(signal.SIGINT, self._handle_interrupt)
        signal.signal(signal.SIGTERM, self._handle_interrupt)
        os.makedirs(HEATMAP_DIR, exist_ok=True)
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database before collection"""
        print("🛢️ Initializing database...")
        try:
            self.db.init_database()
            counts = self.db.get_traces_collected()
            print(f"✅ Database ready | Target: {TRACES_PER_SITE} traces/site")
            print(f"📊 Current counts: {counts}")
        except Exception as e:
            print(f"❌ Database error: {str(e)}")
            sys.exit(1)

    def _handle_interrupt(self, sig, frame):
        print("\n🛑 Shutting down gracefully...")
        self.running = False
        if self.driver:
            self.driver.quit()
        sys.exit(0)

    def initialize(self):
        """Initialize browser session"""
        print("🚀 Initializing browser...")
        chrome_options = Options()
        chrome_options.add_argument("--window-size=1200,800")
        
        try:
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            self.wait = WebDriverWait(self.driver, COLLECTION_TIMEOUT)
            
            print("🌐 Loading fingerprinting page...")
            self.driver.get(FINGERPRINTING_URL)
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(INITIAL_LOAD_DELAY)
            print("✅ Ready for collection")
        except Exception as e:
            print(f"❌ Browser initialization failed: {str(e)}")
            sys.exit(1)

    def collect_traces(self):
        """Main collection loop with immediate database updates"""
        while self.running:
            website = self._select_next_website()
            if not website:
                break
            
            print(f"\n🔍 Starting trace for: {website}")
            
            for attempt in range(MAX_RETRIES):
                try:
                    trace_data = self._collect_single_trace(website)
                    if trace_data:
                        # Immediately save to database
                        website_idx = WEBSITES.index(website)
                        if self.db.save_trace(website, website_idx, trace_data):
                            print(f"✅ Saved trace #{self.db.get_traces_collected()[website]}")
                            break
                        else:
                            raise Exception("Database save failed")
                except Exception as e:
                    print(f"❌ Attempt {attempt+1} failed: {str(e)}")
                    if attempt == MAX_RETRIES-1:
                        print(f"⚠️ Giving up on {website}")
                    time.sleep(2)
            
            # Periodic progress save
            if self.db.get_traces_collected()[website] % 10 == 0:
                self._save_progress()

        self._save_progress()
        print("\n🎉 Collection complete!")
        print(f"📊 Final counts: {self.db.get_traces_collected()}")

    def _collect_single_trace(self, website):
        """Collect one trace and return data without storing in memory"""
        try:
            # Start trace collection
            trace_button = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Collect Trace')]")))
            trace_button.click()
            self.wait.until(lambda d: "collecting" in d.find_element(
                By.XPATH, "//div[@role='alert']").text.lower())
            
            time.sleep(ACTION_DELAY)

            # Open website in new tab
            self.driver.switch_to.new_window('tab')
            self.driver.get(website)
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(INITIAL_LOAD_DELAY)

            # Simulate activity
            start_time = time.time()
            while time.time() - start_time < SCROLL_DURATION:
                scroll_pos = random.random()
                self.driver.execute_script(
                    f"window.scrollTo(0, document.body.scrollHeight*{scroll_pos});")
                time.sleep(0.3)

            # Return to main tab
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[0])
            time.sleep(ACTION_DELAY)

            # Get trace data directly without intermediate storage
            trace_data = self.driver.execute_script("""
                return fetch('/api/get_results')
                    .then(r => r.json())
                    .then(d => d.traces?.slice(-1)[0] || [])
                    .catch(() => null);
            """)
            
            if not trace_data:
                raise Exception("No trace data received")
            
            return trace_data

        except Exception as e:
            # Clean up if something went wrong
            try:
                self.driver.switch_to.window(self.driver.window_handles[0])
            except:
                pass
            raise

    def _is_collection_complete(self):
        counts = self.db.get_traces_collected()
        return all(count >= TRACES_PER_SITE for count in counts.values())

    def _select_next_website(self):
        counts = self.db.get_traces_collected()
        needed = [w for w in WEBSITES if counts[w] < TRACES_PER_SITE]
        return random.choice(needed) if needed else None

    def _save_progress(self):
        """Periodically export data to JSON"""
        try:
            self.db.export_to_json(OUTPUT_FILE)
            print(f"💾 Progress saved to {OUTPUT_FILE}")
        except Exception as e:
            print(f"⚠️ Failed to save progress: {str(e)}")

if __name__ == "__main__":
    collector = FingerprintCollector()
    print("\n" + "="*50)
    print("🌐 Website Fingerprinting Collector")
    print("="*50 + "\n")
    
    collector.initialize()
    collector.collect_traces()
    
    print("\n" + "="*50)
    print("🏁 Collection completed")
    print("="*50 + "\n")
    
    if collector.driver:
        collector.driver.quit()