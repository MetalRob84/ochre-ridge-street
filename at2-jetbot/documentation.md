 **AT2 Documentation** 
 **Student:** Robert Street **Date:** 04/12/2026

1. **Pipeline Overview**
    

This pipeline takes a live camera feed from the JetBot and drives a defined road on the instructor track. Input: camera frames. Output: motor commands. When the collision classifier reports a blocked probability at or above the threshold, the robot stops. When it reports free again, the robot resumes road following.

2. **Road Following — Approach and Parameters**
    

|                              |           |                                        |                                    |
| ---------------------------- | --------- | -------------------------------------- | ---------------------------------- |
| **Parameter**                | **Value** | **Effect of increase**                 | **Effect of decrease**             |
| **Steering gain**            | 0.02      | steering weave or oscillating increase | Steers too slow and feels sluggish |
| **Steering derivative gain** | 0.0       | Makes steering twitchy and erratic     | Steering gets too loose            |
| **Steering bias**            | 0.0       | Steering goes right                    | Steering goes left                 |
| **Nominal speed**            | 0.15      | Speeds up but response lowers          | The bot doesn’t move               |

How did you arrive at these values?

Many runs and a lot of trial and error.

What was your tuning process?

Tune one parameter and see what happens. If it is good, leave it. If not adjust and try again.


3. **Collision Avoidance — Model and Threshold**
    

|                                         |                                       |
| --------------------------------------- | ------------------------------------- |
| Item                                    | Value                                 |
| Model Used                              | ResNet18, two classes (free, blocked) |
| Training dataset and image counts       | Blocked (80 images), Free (62 images) |
| Blocked probability threshold           | 0.5                                   |
| Rationale for threshold                 | Gave the best results from many tests |
| False positive rate at threshold        | 0.7                                   |
| False negative (miss) rate at threshold | 0.3                                   |

**Describe the conditions under which the classifier is reliable.**

It is reliable when light is constant and at a bright enough level, and when there are distinct colour variations.

**Describe the conditions where it degrades.**

When the light is too low or too high and/or when there are many irregular and moving shadows.

4. **Combined Behaviour — Architecture**
 <img width="1489" height="227" alt="Screenshot 2026-12-09 075820" src="https://github.com/user-attachments/assets/69fe80e3-bc83-44d2-8e98-17f8be87055c" />
  

**1. How are the two models integrated?**

The Road Following Model uses ResNet18 to predict steering directions and control the robot's motors, while the Collision Detection Model uses a separate ResNet18 to identify obstacles. Both models use the same camera input, but collision detection takes priority and determines whether the robot can continue following the road.

**2. What runs on each loop iteration?**

Each iteration retrieves the latest camera frame and passes it to the Collision Detection Model to check for obstacles. If the path is clear, the Road Following Model controls the motors; if blocked, the robot stops and activates the DuckDetector in a background thread to analyse the obstacle.

**3. How does the decision node work?**

The decision node is the if cd.update(change) statement, which determines whether the path is blocked or clear. If clear, the robot continues road following; if blocked, it stops and uses the VLM to identify the obstacle's position and determine an avoidance direction.

**5. Test Evidence**

|   |   |   |   |   |   |
|---|---|---|---|---|---|
|**Run**|**Obstacle** **and distance**|**Lighting**|**Blocked probability**|**Stopped and resumed**|**Result**|
|**1**|Empty road|Normal|0.0|no|TN|
|**2**|Duck 30 cm|Normal|0.8|Yes|TP|
|**3**|Duck 100 cm|Normal|0.1|no|TN|
|**4**|Duck at the edge of the view 60 cm|Normal|0.3|yes|FP|
|**5**|Duck 30cm|Bright|0.7|Yes|TP|
|**6**|Empty road|Shadows|0.0|no|TN|
|**7**|Duck 30cm|Shadows|0.4|Yes|TP|

Overall: 6 successful loops out of 7 runs. Success rate: 90%

**6. Known Limitations and Edge Cases**

Document at least three limitations you observed:

- What conditions cause road following to fail? 
    

Moving shadows, poor condition of one of the road tiles.

- What conditions cause the classifier to produce false positives or misses? 
    

Bright spots caused false positives. A small duck in a shadow caused a miss.

- What would need to change before this could run in a real mine corridor?
    

A lot more pictures of all conditions of the mine, add lighting to the drone, add a lidar.

Honest documentation of limitations is better evidence than claiming it works in all conditions.

![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAACCAYAAACZgbYnAAAAAXNSR0IArs4c6QAAAAtJREFUGFdjYIABAAAKAAGvCxcwAAAAAElFTkSuQmCC)

**7. Knowledge Evidence**

Explain each of these in your own words, using your own results as examples:

- **Image regression versus image classification:** what each model outputs, and why the pipeline needs both
    
- Image regression (Road Following): The model outputs two continuous values (x, y) representing the predicted steering position. This allows the robot to estimate where it should steer to remain on the road.
    
- Image classification (Collision Detection): The model predicts whether the path is blocked or clear.
    

Both are needed because the robot must know how to follow the road and when it needs to stop for an obstacle.

- **ResNet18 transfer learning:** what you kept from the pretrained network, what you replaced, and why a small dataset can work
    

Both models use ResNet18 as their base architecture, keeping the pretrained layers to extract useful image features such as edges, shapes and textures. I replaced the original fully connected layer with torch.nn.Linear(512, 2) so each model could produce outputs specific to its task, allowing it to learn from a relatively small dataset without training the entire network from scratch.

- **TensorRT** **optimisation:** what the build step does, and why the engine must be built on the device that runs it
    

TensorRT optimisation converts a trained model into an optimised inference engine, improving processing speed and reducing computational overhead on the Jetson device. The engine needs to be built on the device that will run it because TensorRT optimisations depend on the device's GPU architecture, supported operations and software environment.

- **Thresholds:** the trade-off between false positives and misses, with your threshold and your numbers
    

The classification threshold determines how confident the Collision Detection Model must be before classifying an image as blocked. A lower threshold catches more obstacles but increases false positives, while a higher threshold reduces false alarms but risks missing real obstacles. My threshold was 0.5.

Overall: 6 successful loops out of 7 runs. Success rate: 90%
