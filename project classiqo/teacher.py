
""" FOR PROPER DOCUMENTATION READ DOCSTRINGS ONLY
teacher.py — CustomTkinter teacher dashboard

Displays a live dashboard of student help requests pulled from a thread-safe
`queue.Queue` provided by the server layer. Each request renders as a button
showing the student's name and their current wait time. Clicking a button clears
that student's request. New requests trigger a centered toast notification.

Public entrypoint:
    run(help_queue: queue.Queue) -> None

Expected queue payloads (produced by server):
    {
        "first_name": str,
        "last_name": str,
        "ts": float,     # epoch seconds when the request was created
    }

Dependencies:
    - customtkinter (imported as `ctk`)
    - Python stdlib: queue, time

Threading assumptions:
    - `help_queue` is a `queue.Queue` shared with a Flask server thread.
    - This module only *reads* from `help_queue` using `get_nowait()` inside
      the Tk main thread via a periodic `.after()` loop.

Usage example:
    import queue
    from teacher import run

    if __name__ == "__main__":
        q = queue.Queue()
        # elsewhere, a server thread puts dicts into q
        run(q)

Notes:
    - The UI updates every 1s via `root.after(1000, process)`.
    - Only one queued request is pulled per cycle (intentional throttling).
"""

import customtkinter as ctk
import queue
import time
def run(help_queue):

    """
    Start the teacher dashboard UI and begin polling `help_queue`.

    Args:
        help_queue: A thread-safe `queue.Queue` of dict payloads with keys
            `first_name`, `last_name`, and `ts` (epoch seconds).

    Returns:
        None. This function blocks at `root.mainloop()`.

    Side Effects:
        - Creates a top-level Tk window.
        - Periodically reads from `help_queue`.
        - Appends to `app.log` (best-effort; errors are swallowed).
    """
    #  Tk root + chrome
    root = ctk.CTk()
    root.title("Dashboard")
    root.configure(fg_color="#f7fafb")  # outer background

    chrome = ctk.CTkFrame(root, fg_color="#B8E6CD", corner_radius=18)
    chrome.pack(expand=True, fill="both", padx=12, pady=12)


    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")  
    ctk.set_appearance_mode("light")
    # Make the window background closer to the web page
    root.configure(fg_color="#f7fafb")

    # get a rolling window to prevent edge case
    row = ctk.CTkScrollableFrame(chrome, width=180, height=260)
    row.pack(fill="both", expand=True, padx=16, pady=16)
    # process help requests from the queue and feed into the GUI
    # handle empty or full errors in help_queue 
    # this is a loop that continues as long as program lives


     # Request model

     
# some random thoughts....before i build process()
# each time .after calls, the mainloop should 1. refresh waittime on existing students, call a poll, if nonempty, call a button, post right, schdule next .after
# when call refresh_waitime (update stringvar, return nothing), for each existing button, recalculate duration, format_time , update textvariable (ctkinter will automatically update it)
# poll = need to get queue non block, break down data, create new button object, call the toast method
# we call the toast manager and render toast



    class Request:

        """initialise a class to handle all requests, so we can create each request button conviniently, updates its duration, technically we can start tkinter UI
        in here, but its bad coding practice, threading risks.
        attributes: name first, last, ts
        method, update_duration and get_duration, get names get durations
        static method format_time(seconds) --> str
        special name method print details of the request def __str__() "{first} {last} — HH:MM:SS" (for logging)
        """ 
        
        def __init__(self, first_name:str, last_name:str, ts:float):
            self.first_name = first_name
            self.last_name = last_name
            self.ts = ts
            self.duration = "need update and make a button"

        @staticmethod
        def format_time(seconds: float) -> str:
        # """Format elapsed seconds as a compact label.
        # Args:
        # Seconds: Elapsed seconds (may be fractional/negative).
        # Returns:
        # A string like '07s', '3m:14s', or '>1hr'.        
        

            seconds = int(max(0,seconds))

            if 0 < int(seconds) < 60:
                return f"{seconds:02}s"
            
            elif int(seconds) < 60*60: 
                minutes = seconds//60
                seconds = seconds % 60
                return f"{minutes}m:{seconds}s"
            
            else:
                return ">1hr" #max 1 hours
            
        def update_duration(self) -> "Request":
            self.duration = self.format_time(time.time() - self.ts)
            return self
        def get_first(self)->str:
            return self.first_name
        
        def get_last(self)->str:
            return self.last_name

        def get_duration(self)-> str:
            return self.duration
        
        def __str__(self)-> str:
            return f"{self.first_name} {self.last_name} — {self.duration}"
    # neat logging, uses file I/O and special methods from Class Requests
    def _log(tag: str, message: str) -> None:
        t = time.localtime()
        ts = f"{t.tm_year:04d}-{t.tm_mon:02d}-{t.tm_mday:02d} {t.tm_hour:02d}:{t.tm_min:02d}:{t.tm_sec:02d}"
        try:
            with open("app.log", "a", encoding="utf-8") as _f:
                _f.write(f"[{ts}] {tag}: {message}\n")
        except Exception:
            pass

#  Button lifecycle


    buttons = {}    

    def clear(button):
        """Remove a student's request from UI and log the action.

        Args:
            button: The CTkButton tied to this request.

        Behavior:
            - Logs the cleared request if tracked.
            - Removes from internal map.
            - Destroys the Tk widget.
        """
        t = time.localtime()
        tsline = f"{t.tm_year:04d}-{t.tm_mon:02d}-{t.tm_mday:02d} {t.tm_hour:02d}:{t.tm_min:02d}:{t.tm_sec:02d}"
        req_tuple = buttons.get(button)  
        if req_tuple is not None:
            _, student = req_tuple

            _log("CLEARED", str(student)) 
        buttons.pop(button, None)
        button.destroy()   

    def create_button(first_name,last_name,student_duration):
        """Create a request button and its backing StringVar.

        Args:
            first_name: Student first name.
            last_name: Student last name.
            student_duration: Initial formatted duration string.

        Returns:
            (var, btn): where `var` is the StringVar bound to button text,
            and `btn` is the configured CTkButton (command attached).
        """
        var = ctk.StringVar(master=root,value = f"{first_name} {last_name}\n{student_duration}")
    
        btn = ctk.CTkButton(row,textvariable=var,fg_color="#0a8f32",hover_color="#bb2929",text_color="white",corner_radius=14,height=60)

        
        btn.configure(command = lambda button = btn: clear(button))
        return var, btn

    def update_button(var,student):
        """Refresh the label for an existing request button."""
        student.update_duration()
        var.set(f"{student.get_first()} {student.get_last()}\n{student.get_duration()}")
        
      # Toasts
    def toast(msg, ms=1200):
        """Show a centered, transient toast notification.

        Args:
            msg: Message to display.
            ms: Requested lifetime in milliseconds (NOTE: currently unused;
                the window is destroyed after 5000ms to match original code).

        Side Effects:
            Creates a Toplevel window that self-destroys.
        """
        W, H = 1120, 220
        PAD_X = 18
        PAD_TOP, PAD_BOTTOM = 18, 18
        # these from google
        BG   = "#111827"  
        CARD = "#111827"  
        TXT  = "#fde047" 

        t = ctk.CTkToplevel(root)
        t.overrideredirect(True)
        t.attributes("-topmost", True)
        t.configure(fg_color=BG)

        card = ctk.CTkFrame(t, fg_color=CARD, corner_radius=14)
        card.pack(expand=True, fill="both")

        lbl = ctk.CTkLabel(
            card,
            text=msg,
            text_color=TXT,
            font=ctk.CTkFont(size=80, weight="bold"),  
            wraplength=W - 2*PAD_X,
            justify="center",
        )
        lbl.pack(padx=PAD_X, pady=(58, 4))  

        t.update_idletasks()
        sw, sh = t.winfo_screenwidth(), t.winfo_screenheight()
        x = (sw - W) // 2
        y = (sh - H) // 2
        t.geometry(f"{W}x{H}+{x}+{y}")
        t.after(5000, t.destroy)

    
# random thoughts:        
# when loop checks, we try to get a queue, if success, we make it into a request object, we make a {button:(request,variable)} pair
# each time we check if button exist, if exist, we update duration on request which feeds into button, since the only 
# case button object would be gone is when flask call back on teacher click via clear command, we pop dict in the clear function
# main function where everything runs, get queue, initialise button and request objects, initialise toast, than updates all the button objects time
# sends new button, corresponding toast, update time for existing buttons via forloop all at once, when.after from the last loop triggers, tkinter runs this block
# process all the above and we schedule the next round of process via .after again

   # Main scheduler loop
    def process():
        """One UI tick: pull at most one new request, update all buttons, reschedule.

        Behavior:
            1) Non-blocking poll of `help_queue` for a single request dict.
            2) If found, log it, create a Request model + button, pack into UI,
               trigger a toast, and STOP pulling more from the queue this tick
               (intentional throttling via `break`).
            3) Iterate existing buttons, refresh their durations.
            4) Reschedule `process` to run again in ~1s.

        Side Effects:
            - Mutates `buttons` map.
            - Creates/destroys Tk widgets.
            - Reads from `help_queue`.
        """
         # 1) Pull at most one item per cycle
        while True:

            try:
                helps = help_queue.get_nowait()
                

            except queue.Empty:
                break
            
            first_name = helps["first_name"]
            last_name = helps["last_name"]
            ts = helps["ts"]

            student = Request(first_name, last_name,ts).update_duration()

            _log("ENQUEUED", str(student)) 
            student_duration = student.get_duration()

            (var, student_button) = create_button(first_name,last_name,student_duration)

            buttons[student_button] = (var, student)

            student_button.pack(fill = "x", padx=12, pady=13)
            toast(f"{first_name} {last_name} needs help!")
            break


         # 2) Refresh existing buttons

        for button, (var, student) in list(buttons.items()):
            if button.winfo_exists():
                update_button(var,student)
            else:
                continue
          # 3) Reschedule next callback
        root.after(1000,process)
        return
    root.after(0, process)
    root.mainloop()

# ------------------------------ Known Limitations ------------------------------
# - The `toast(ms=...)` argument is not honored; lifetime is fixed at 5000ms to
#   preserve original behavior..
# - Only one queue item is consumed per visit by design. as it is used for a small primary school 
#   my sister teach,For bursty loads,i can drain a bounded number per cycle before breaking.
# - Buttons are keyed by widget identity; for idempotency across restarts,
#   key by a stable request id instead.