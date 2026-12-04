import torch
import torchvision.transforms as transforms
import torch.nn.functional as F
import PIL.Image
 

class CollisionDetection:
 
    def __init__(self, model, robot, threshold=0.5):
        self.robot = robot
        self.model = model
        self.threshold = threshold
        self.prob_blocked = 0.0   # latest probability, for the blocked slider
 
        self.mean = None
        self.std = None
 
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
 
    def update(self, change):
        x = self.preprocess(change['new'])
        with torch.no_grad():
            y = self.model(x)
        y = F.softmax(y, dim=1)
 
        self.prob_blocked = float(y.flatten()[0])
        return self.prob_blocked >= self.threshold
 
