from flask import Flask, request, Response
import plivo
import os
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)


AUTH_ID = os.getenv("PLIVO_AUTH_ID")
AUTH_TOKEN = os.getenv("PLIVO_AUTH_TOKEN")
PLIVO_NUMBER = os.getenv("PLIVO_NUMBER")
ASSOCIATE_NUMBER = os.getenv("ASSOCIATE_NUMBER")

client = plivo.RestClient(AUTH_ID, AUTH_TOKEN)


@app.route("/")
def home():
    return """
    <h2>Plivo IVR Demo</h2>
    <form action="/call" method="post">
        <input name="phone" placeholder="Enter phone number with country code"/>
        <button type="submit">Make Call</button>
    </form>
    """

@app.route("/call", methods=["POST"])
def make_call():
    phone = request.form.get("phone")

    try:
        response = client.calls.create(
            from_=PLIVO_NUMBER,
            to_=phone,
            answer_url="https://cactoid-disgruntledly-helena.ngrok-free.dev/level1",
            answer_method="POST"
        )
        return f"Call initiated: {response}"

    except Exception as e:
        return f"Error occurred: {str(e)}"


@app.route("/level1", methods=["POST"])
def level1():
    xml = """
    <Response>
        <GetInput action="https://cactoid-disgruntledly-helena.ngrok-free.dev/level2"
                  method="POST"
                  numDigits="1"
                  timeout="5"
                  retries="2">
            <Speak>
                Press 1 for English.
                Press 2 for Spanish.
            </Speak>
        </GetInput>

        <Speak>No input received. Goodbye.</Speak>
    </Response>
    """
    return Response(xml, mimetype="text/xml")


@app.route("/level2", methods=["POST"])
def level2():
    digit = request.form.get("Digits")

    if digit == "1":
        return """
        <Response>
            <Speak>You selected English.</Speak>
            <Play>https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3</Play>
        </Response>
        """

    elif digit == "2":
        xml = f"""
        <Response>
            <Speak>Connecting to associate.</Speak>
            <Dial action="https://cactoid-disgruntledly-helena.ngrok-free.dev/dial-status" method="POST">
                {ASSOCIATE_NUMBER}
            </Dial>
        </Response>
        """
        return Response(xml, mimetype="text/xml")

    else:
        xml = """
        <Response>
            <Speak>Invalid selection. Returning to main menu.</Speak>
            <Redirect method="POST">
                https://cactoid-disgruntledly-helena.ngrok-free.dev/level1
            </Redirect>
        </Response>
        """
        return Response(xml, mimetype="text/xml")
    
@app.route("/dial-status", methods=["POST"])
def dial_status():
    dial_status = request.form.get("DialStatus")

    print("Dial status webhook hit")
    print(request.form)

    if dial_status == "completed":
        message = "The call has ended successfully. Goodbye."
    elif dial_status == "busy":
        message = "The associate line is busy. Returning to main menu."
        return Response(f"""
        <Response>
            <Speak>{message}</Speak>
            <Redirect method="POST">
                https://cactoid-disgruntledly-helena.ngrok-free.dev/level1
            </Redirect>
        </Response>
        """, mimetype="text/xml")
    else:
        message = "The call could not be connected. Returning to main menu."
        return Response(f"""
        <Response>
            <Speak>{message}</Speak>
            <Redirect method="POST">
                https://cactoid-disgruntledly-helena.ngrok-free.dev/level1
            </Redirect>
        </Response>
        """, mimetype="text/xml")

    return Response(f"""
    <Response>
        <Speak>{message}</Speak>
    </Response>
    """, mimetype="text/xml")


if __name__ == "__main__":
    app.run(port=5000, debug=True)