import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

API_URL = "http://127.0.0.1:8000"


def send_request(endpoint, method="GET", data=None):
    """Send an HTTP request to the containerized REST API."""

    url = f"{API_URL}{endpoint}"

    headers = {"Content-Type": "application/json"}

    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")

    request = Request(
        url,
        data=body,
        headers=headers,
        method=method
    )

    try:
        with urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result

    except HTTPError as error:
        print(f"HTTP error: {error.code}")
        print(error.read().decode("utf-8"))
    except URLError as error:
        print(f"Connection error: {error.reason}")
    except TimeoutError:
        print("Request timed out.")

    return None


def check_connection():
    """Check connection with the Dockerized API."""

    result = send_request("/health")

    if result:
        print("\nAPI connection successful!")
        print(json.dumps(result, indent=4))
        return True

    print("\nAPI connection failed.")
    return False


def create_task():
    """Create a new task through the REST API."""

    title = input("Enter task title: ")
    description = input("Enter task description: ")

    result = send_request(
        "/tasks",
        method="POST",
        data={
            "title": title,
            "description": description
        }
    )

    if result:
        print("\nTask created successfully!")
        print(json.dumps(result, indent=4))


def list_tasks():
    """Retrieve all tasks from the database."""

    result = send_request("/tasks")

    if result:
        print("\nTasks stored in PostgreSQL:")

        for task in result["tasks"]:
            print(
                f"\nID: {task['id']}"
                f"\nTitle: {task['title']}"
                f"\nDescription: {task['description']}"
                f"\nCompleted: {task['completed']}"
            )

        print(f"\nTotal tasks: {result['count']}")


def main():
    """Main menu of the host application."""

    print("================================")
    print(" TaskFlow Host Client")
    print("================================")

    if not check_connection():
        return

    while True:
        print("\n1. Create a new task")
        print("2. Display all tasks")
        print("3. Exit")

        choice = input("\nSelect an option: ")

        if choice == "1":
            create_task()
        elif choice == "2":
            list_tasks()
        elif choice == "3":
            print("Exiting TaskFlow Host Client.")
            break
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
