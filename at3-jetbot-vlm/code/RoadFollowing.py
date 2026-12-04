import torch
import torchvision.transforms as transforms
import PIL.Image
import numpy as np
 

class RoadFollowing:
    def __init__(self, model, robot,
                 steering_gain=0.04, steering_dgain=0.02, steering_bias=0.0):
        self.robot = robot
        self.model = model
 
        self.mean = 0.0
        self.std = 0.0
 
        self.angle = 0.0
        self.angle_last = 0.0
 
        # tunable gains (speed is passed in to execute())
        self.steering_gain = steering_gain
        self.steering_dgain = steering_dgain
        self.steering_bias = steering_bias
 
        self.startModel()
 
    def startModel(self):
        self.device = torch.device('cuda')
        self.model = self.model.to(self.device)
        self.model = self.model.eval().half()
 
        self.mean = torch.Tensor([0.485, 0.456, 0.406]).cuda().half()
        self.std = torch.Tensor([0.229, 0.224, 0.225]).cuda().half()
 
    def preprocess(self, image):
        image = PIL.Image.fromarray(image)
        image = transforms.functional.to_tensor(image).to(self.device).half()
        image.sub_(self.mean[:, None, None]).div_(self.std[:, None, None])
        return image[None, ...]
 
    def execute(self, change, speed):
        """Return [left, right] motor values. `speed` is the base forward speed."""
        image = change['new']
        with torch.no_grad():
            xy = self.model(self.preprocess(image)).float().cpu().numpy().flatten()
        x = xy[0]
        y = (0.5 - xy[1]) / 2.0
 
        self.angle = np.arctan2(x, y)
        pid = (self.angle * self.steering_gain
               + (self.angle - self.angle_last) * self.steering_dgain)
        self.angle_last = self.angle
 
        steering = pid + self.steering_bias
 
        left = max(min(speed + steering, 1.0), 0.0)
        right = max(min(speed - steering, 1.0), 0.0)
        return [left, right]
 
