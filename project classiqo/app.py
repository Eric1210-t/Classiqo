# so ill start the program here
# initialise server(background thread) and tkinter gui(main thread)
# server will create a flask app object
# takes the server requests and process it as a queue
# sends the it to the gui to display    
import server
import queue
import threading
import events
import teacher
import time
"""app.py — Entry point for classiqo (server + teacher UI)

Starts two cooperating components:

1) Flask server (background thread)
   - Created via `server.create_app(help_queue)`
   - Listens on 127.0.0.1:5000
   - Produces validated help events and enqueues them into `help_queue`.

2) CustomTkinter teacher UI (main thread)
   - Started by `teacher.run(help_queue)`
   - Renders a live dashboard of queued help requests.

Concurrency Model:
    - A single `queue.Queue` instance (`help_queue`) is shared between the
      Flask thread (producer) and the Tk main thread (consumer).
    - The Flask server enqueues dict payloads; the UI polls using `.get_nowait()`.
    - The Flask thread is marked `daemon=True` so the process can exit when the
      main thread (Tk) ends.

Logging:
    - `log()` appends timestamped lines to `app.log`.
    - File writes are serialized with `_log_lock` to avoid interleaving.

Usage:
    $ python app.py

Side Effects:
    - Opens a listening socket on 127.0.0.1:5000.
    - Creates/updates `app.log` in the working directory.
"""
_log_lock = threading.Lock()
"""Append a timestamped log line to app.log (thread-safe).

Args:
    msg: Message to write (a trailing newline is added automatically).

Side Effects:
    - Opens/creates `app.log` and appends one line.
"""
def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    line = f"[{ts}] {msg}\n"
    with _log_lock:
        with open("app.log", "a", encoding="utf-8") as f:
            f.write(line)



def main():
    """Program entry: start Flask on a background thread and run the teacher UI.

    Flow:
        1) Construct a thread-safe `queue.Queue` for cross-thread events.
        2) Build the Flask app bound to that queue.
        3) Launch Flask in a daemon thread (no reloader, no debug).
        4) Start the CustomTkinter teacher UI in the main thread (blocking).

    Notes:
        - If the Flask thread crashes, its exception is logged and re-raised
          inside the thread; the Tk mainloop continues unless the exception is
          propagated via additional handling (not implemented here).
    """
        # 1) Shared queue between server (producer) and UI (consumer)
    help_queue = queue.Queue()

    log("App starting, queue created")

     # 2) Build Flask app
    flask_app = server.create_app(help_queue)

    log("Flask app created")
     # 3) Background Flask server
    def run_flask():
        try: 
            log("Flask thread starting on 127.0.0.1:5000")

            flask_app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
        except Exception as e: 
            log(f"Flask thread crashed: {e!r}") 
            raise 

    server_thread = threading.Thread(target=run_flask, daemon=True)
    server_thread.start()
    log("Flask thread started (daemon=True)")

     # 4) Launch the teacher UI on the main thread (blocks until window closes)
    log("Starting teacher UI on main thread") 

    teacher.run(help_queue)


if __name__ == "__main__":
    main()