from openai import APIConnectionError, AuthenticationError, OpenAIError

from config import check_network, validate_config
from workflow import build_workflow


def print_startup_error(title: str, details: list[str]) -> None:
    print(f"\nStartup check failed: {title}\n")
    for detail in details:
        print(f"- {detail}")


def run_alert(alert: str) -> None:
    config_issues = validate_config()
    if config_issues:
        print_startup_error("configuration issue", config_issues)
        return

    network_issue = check_network()
    if network_issue:
        print_startup_error("network issue", [network_issue])
        return

    app = build_workflow()
    result = app.invoke({"alert": alert})

    print("\n=== FINAL RESULT ===\n")
    print(result["final_response"])
    print("\n=== ROUTE ===\n")
    print(result.get("route", "unknown"))
    print("\n=== OUTCOME ===\n")
    print(result.get("outcome", "No workflow outcome generated."))


def main() -> None:
    alert = """
    Alert: Multiple failed logins
    User: jdoe
    IP: 1.2.3.4
    """

    try:
        run_alert(alert)
    except AuthenticationError:
        print_startup_error(
            "authentication issue",
            [
                "The OpenAI API key was rejected. Double-check OPENAI_API_KEY in the local .env file.",
            ],
        )
    except APIConnectionError:
        print_startup_error(
            "network issue",
            [
                "The app could not reach the OpenAI API. Check your internet connection or run outside a restricted sandbox.",
            ],
        )
    except OpenAIError as exc:
        print_startup_error("OpenAI client issue", [str(exc)])


if __name__ == "__main__":
    main()
