import flask
import events
# using PRG pattern to avoid form resubmission, we will create a master function create app so we can call in app.py, when the
# server imports, we initialise the decorators to link the url to corrsponding view functions, and when student post a request, we get payload
# from front end, call the event and process the data, then redirect to home page, if there is any error in the POST, we catch it
# and display the error message on home page
def create_app(help_queue):
    app = flask.Flask(__name__)
    # here student has to actions: get home page(handle wait here) or post help request)
    # we bind url rule "/" to student_page view function, and render student.html template with wait time and error message if any
    # http://localhost:5000/
    @app.route("/")
    def student_page():
        wait = flask.request.args.get("wait", default = None)   
        error = flask.request.args.get("error", default = None)
        return flask.render_template("student.html", wait=wait, error=error)
    # we bind url rule "/help" to help_request function, which handles the POST request when student submits help request form
    # http://localhost:5000/help is never viewed directly, only used to handle form submission internally
    # we get first and last name from form data, call events.build_help_request to validate and create event dict
    # if successful, we add event to help_queue and redirect to home page with wait status updated to True
    # if there is any error, we catch it and redirect to home page with error message, wait = False
    # 
    @app.route("/help", methods=["POST"])
    def help_request():
        """
        Handle the student's "request help" form submission (PRG endpoint).

        Form fields:
            first_name: str
            last_name:  str

        Flow:
            1) Extract names from form data.
            2) Validate & build event via `events.build_help_request(...)`.
               - On ValueError: redirect to "/" with ?error=...&wait=false
            3) Enqueue event into `help_queue`.
            4) Redirect to "/" with ?wait=true (no error).

        Returns:
            A redirect (302) response to "/" carrying query parameters for UI.
        """
        first_name = flask.request.form.get("first_name")
        last_name = flask.request.form.get("last_name")
        wait = False
        try:
            event = events.build_help_request(first_name, last_name)

        except ValueError as e:
            return flask.redirect(flask.url_for("student_page", error=str(e), wait=wait))
        
        
        # Successful build: enqueue and inform UI to show waiting state.
        help_queue.put(event)

        wait = True
        return flask.redirect(flask.url_for("student_page", wait=wait))
    
    return app
    #return the flask object

    # server is for routing that is why every url rule, wheather visible in the broswer or not, always eventtually points to a valid html (can be redirected)