# ─────────────────────────────────────────────────────────
# PASTE THIS INSIDE A PYTHON SCRIPT BOX IN CHOREGRAPHE
# Works with Python 2.7 — no external libraries needed
# IMPORTANT: Run pc_detector.py on your PC FIRST
# then click Play in Choregraphe
# ─────────────────────────────────────────────────────────

import socket
import threading
import time


# ─── Config ───────────────────────────────────────────────
PC_IP   = "127.0.0.1"   # same PC = 127.0.0.1
PC_PORT = 12345
# ──────────────────────────────────────────────────────────


class MyClass(GeneratedClass):

    def __init__(self):
        GeneratedClass.__init__(self)
        self.tts        = ALProxy("ALTextToSpeech")
        self.motion     = ALProxy("ALMotion")
        self.posture    = ALProxy("ALRobotPosture")
        self.leds       = ALProxy("ALLeds")
        self.is_running = False
        self.is_walking = False

    def onLoad(self):
        self.is_running = False
        self.is_walking = False

    def onUnload(self):
        self.is_running = False

    def onInput_onStart(self):
        self.is_running = True
        t = threading.Thread(target=self.run)
        t.start()

    def onInput_onStop(self):
        self.is_running = False
        self.onUnload()
        self.onStopped()

    # ─── Helper Methods ───────────────────────────────────

    def log(self, text):
        """Safe logging for Python 2.7."""
        self.logger.info(str(text).encode("utf-8"))

    def speak(self, text):
        self.log("NAO says: " + str(text))
        self.tts.say(str(text))

    def start_walking(self):
        if not self.is_walking:
            self.log("NAO walking.")
            self.motion.moveToward(0.5, 0, 0)
            self.is_walking = True

    def stop_walking(self):
        if self.is_walking:
            self.log("NAO stopped.")
            self.motion.stopMove()
            self.is_walking = False

    def flash_red(self):
        self.leds.fadeRGB("FaceLeds", 0xFF0000, 0.1)
        time.sleep(0.3)
        self.leds.fadeRGB("FaceLeds", 0xFFFFFF, 0.1)

    def flash_green(self):
        self.leds.fadeRGB("FaceLeds", 0x00FF00, 0.1)
        time.sleep(0.3)
        self.leds.fadeRGB("FaceLeds", 0xFFFFFF, 0.1)

    # ─── Main Loop ────────────────────────────────────────

    def run(self):
        # NAO stands up
        self.posture.goToPosture("StandInit", 0.5)
        self.speak("Hello. I am ready. I will walk and tell you what I see.")
        time.sleep(1)

        # Connect to PC detector
        self.log("Connecting to PC detector...")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((PC_IP, PC_PORT))
            sock.settimeout(None)
            self.log("Connected to PC detector.")
        except Exception as e:
            self.log("Could not connect: " + str(e))
            self.speak("Could not connect to detection server. Please start the detector first.")
            self.onStopped()
            return

        # Start walking
        self.motion.wakeUp()
        self.start_walking()

        buffer = ""

        try:
            while self.is_running:
                try:
                    sock.settimeout(1.0)
                    data = sock.recv(1024)
                    if not data:
                        self.log("PC disconnected.")
                        break

                    buffer += data.decode("utf-8")

                    # Process each line
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()
                        if line:
                            self.log("Received: " + line)
                            self.stop_walking()
                            self.flash_red()
                            self.speak(line)
                            time.sleep(1)
                            self.flash_green()
                            self.start_walking()

                except socket.timeout:
                    # No data yet — keep walking normally
                    continue
                except Exception as e:
                    self.log("Socket error: " + str(e))
                    break

        finally:
            self.stop_walking()
            self.speak("Goodbye.")
            self.motion.rest()
            sock.close()
            self.log("Done.")
            self.onStopped()