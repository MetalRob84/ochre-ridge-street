Condition 	Road contents 	Distance from JetBot 	Expected 	Blocked probability 	Result (TP / FP / FN / TN)

Normal lighting 	Empty road 	— 	free 		0.0  TN

Normal lighting 	Box 	30 cm 	blocked 	0.8  	TP

Normal lighting 	Box 	60 cm 	blocked 	0.5	  TP

Normal lighting 	Box 	100 cm 	blocked 	0.1	  TN

Shadow across road 	Empty road 	— 	free 	0.0   TN

Shadow across road 	Box 	60 cm 	blocked 		0.4 FN

Bright light 	Empty road 	— 	free 		0.0 TN

Bright light 	Box 	60 cm 	blocked 		0.7 TP

Normal lighting 	Box at the edge of the view 	60 cm 	blocked 		0.3 FP

Track markings in view 	Empty road 	— 	free  0.1 TN


Dark shadows causing false positives and false negatives
No variables were missed.
