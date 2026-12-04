Part 2 — Test your first prompt 
ollama run llava:7b
>>> is the path blocked by an object in duck-01.jpg
 In the image provided, there is a path that appears to be blocked by a large object. The object is blocking the
entire path, making it impossible to pass through it.
time: 20 sec
correct

is the path blocked by an object in clear-01.jpg
 In the image provided, the path appears to be clear and unobstructed. There are no objects blocking the path in
this image.
time: 0.65 sec
correct

>>> is the path blocked by an object in falseneg-01.jpg
 In the image provided, the path appears to be blocked by a large object. The object is blocking the entire path,
making it impossible to pass through it.
>>> time: 0.63 sec
it saw the duck when the jetbot didnt

>>> is the path blocked by an object in falsepos-01.jpg
 Yes, the path in the image is blocked by an object.
>>> time: 0.62 sec
incorrect

>>> is the path blocked by an object in clear-02.jpg
Yes, the path in the image is blocked by an object.
>>> time: 0.53
sort of, it saw the duck, but it was too far to be blocked

Part 3 — Improve the prompt
>>> "Is there a rubber duck in duck-03.jpg? Only respond with: Yes or No
 Yes
>>> time: 0.53

>>> "Is there a rubber duck in clear-01.jpg? Only respond with: Yes or No
 No
>>> time: 0.62
