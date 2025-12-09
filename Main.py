from DBCon import get_consumer_data, get_unprocessed_consumers
from Login import login_to_mseb

def process_consumers(consumers):
    """Login and download bill for each consumer."""
    for consumer in consumers:
        print(f"🔹 Processing {consumer['type']} consumer: {consumer['consumer_no']}")
        driver = login_to_mseb(consumer)

        if driver:
            print(f"✅ Successfully logged in for {consumer['consumer_no']}")
            driver.quit()
        else:
            print(f"❌ Failed to log in for {consumer['consumer_no']}")

def main():
    # Run the process 3 times to ensure retries
    for attempt in range(1, 4):
        print(f"\n🔁 Attempt {attempt} starting...")

        if attempt == 1:
            # First attempt: run the full query
            consumers = get_consumer_data()
        else:
            # Next attempts: only run for unprocessed consumers
            consumers = get_unprocessed_consumers()
            print(consumers)

        if not consumers:
            print("✅ No consumers left to process.")
            break

        process_consumers(consumers)

    print("\n🎯 All attempts completed.")

if __name__ == "__main__":
    main()
