from __future__ import annotations
import argparse, os
from .assistant import PersonalAIAssistant
from .utils.logging import install_redaction_filter

def run():
    install_redaction_filter()
    parser = argparse.ArgumentParser(description="Personal AI Assistant (CLI)")
    parser.add_argument("--once", help="Send a single prompt and exit", default=None)
    parser.add_argument("--provider", help="Force provider (openrouter/gemini/chatgpt)", default=None)
    args = parser.parse_args()

    if args.provider:
        os.environ["ASSISTANT_PROVIDER"] = args.provider

    assistant = PersonalAIAssistant()

    if args.once:
        print(assistant.ask(args.once))
        return

    print("Enter your messages; Ctrl+C to exit.")
    while True:
        try:
            txt = input("> ").strip()
            if not txt:
                continue
            reply = assistant.ask(txt)
            print(reply)
        except KeyboardInterrupt:
            print("\nBye!")
            break

if __name__ == "__main__":
    run()
