from flask import Flask, request, Response
import plivo
import os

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
    return """
    <Response>
        <GetInput action="https://cactoid-disgruntledly-helena.ngrok-free.dev/level2" method="POST" numDigits="1">
            <Speak>Press 1 for English. Press 2 for Spanish.</Speak>
        </GetInput>
    </Response>
    """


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
        return """
        <Response>
            <Speak>Invalid input. Try again.</Speak>
            <Redirect>/level1</Redirect>
        </Response>
        """
    
@app.route("/dial-status", methods=["POST"])
def dial_status():
    print("Dial status webhook hit")
    print(request.form)

    return Response("""
    <Response>
        <Speak>The call could not be completed.</Speak>
    </Response>
    """, mimetype="text/xml")


if __name__ == "__main__":
    app.run(port=5000, debug=True)