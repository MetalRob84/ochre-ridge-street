import base64
import requests
 
# windows = "http://192.168.8.219:11434/api/chat"
# linux   = "http://192.168.8.152:11434/api/chat"
 

class DuckDetector:
    def __init__(
        self,
        vlm_url="http://192.168.0.69:11434/api/chat",
        model="llava:7b",
        keep_alive="1h",
        warm_up=True,
        request_timeout=300,      # seconds for a normal request once the model is loaded
        warm_up_timeout=300,     # first load can be slow
    ):
        self.vlm_url = vlm_url
        self.model = model
        self.keep_alive = keep_alive
        self.request_timeout = request_timeout
        self.warm_up_timeout = warm_up_timeout
 
        self.session = requests.Session()
 
        if warm_up:
            self.warm_up()
 
    def warm_up(self):
        try:
            response = self.session.post(
                self.vlm_url,
                json={"model": self.model, "keep_alive": self.keep_alive},
                timeout=self.warm_up_timeout,
            )
            response.raise_for_status()
           
        except requests.exceptions.RequestException as e:
            print(f"Warm-up failed: {e}")
            
    def check_duck(self, image_path):
        image_base64 = None
        image_bytes = None
        payload1 = None
        payload2 = None
        response1 = None
        response2 = None
        
        try:
            with open(image_path, "rb") as img_file:
                image_bytes = bytearray(img_file.read())

            image_base64 = base64.b64encode(image_bytes).decode("utf-8")

            image_bytes[:] = b"\x00" * len(image_bytes)

            payload1 = {
                "model": self.model,
                "messages": [{
                    "role": "user",
                    "content": (
                        "Is there a rubber duck in this image?"                    
                        "Only respond with: Yes or No"
                    ),
                    "images": [image_base64],
                }],
                "stream": False,
                "keep_alive": self.keep_alive,
                "options": {
                    "temperature": 0
                }
            }
            
            response1 = self.session.post(
                    self.vlm_url,
                    json=payload1,
                    timeout=self.request_timeout,
                )
            
            response1.raise_for_status()
            result1 = response1.json()["message"]["content"].strip().upper()    
            print(result1)
            if result1 != "YES":
                return None

            payload2 = {
                "model": self.model,
                "messages": [{
                    "role": "user",
                    "content": (
                        "What horizontal half is the duck in?"
                        "Only respond with: Right or Left"
                    ),
                    "images": [image_base64],
                }],
                "stream": False,
                "keep_alive": self.keep_alive,
                "options": {
                    "temperature": 0}
            }

            response2 = self.session.post(
                self.vlm_url,
                json=payload2,
                timeout=self.request_timeout,
            )

            response2.raise_for_status()
            result2 = response2.json()["message"]["content"].strip().upper()  

            if result2 == "LEFT":
                return "left"

            elif result2 == "RIGHT":
                return "right"
            else:
                return None

        except requests.exceptions.RequestException as e:
            print("Request Error:", e)
            return None

        except (KeyError, ValueError) as e:
            print("Invalid API response:", e)
            return None
        
        finally:
            if image_bytes is not None:
                image_bytes[:] = b"\x00" * len(image_bytes)
            
            image_base64 = None
            payload1 = None
            payload2 = None

            if response1 is not None:
                response1.close()

            if response2 is not None:
                response2.close()
                



if __name__ == "__main__":
    detector = DuckDetector()
    result = detector.check_duck("duckCheck.jpg")
    print(result)
 
