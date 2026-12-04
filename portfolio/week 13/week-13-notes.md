# Part 2 — Confirm the mine inspection scope #
The AT3 pipeline will monitor one corridor on the instructor track, representing an underground drive at Ochre Ridge Lithium Mine. The JetBot will use camera-based computer vision to identify visible hazards that could affect underground inspection safety. The pipeline will flag three hazards identified in the AT1 scoping report: physical obstructions, which require the robot to stop; visible structural defects, such as cracks or damaged tunnel surfaces, which require the robot to hold position and flag the issue for human inspection; and visible water accumulation or wet surfaces, which require the robot to stop and report the potential hazard. The system will provide hazard alerts and inspection records for review by a human operator. Its purpose is limited to identifying visible hazards, not making autonomous safety decisions.
Hazard responses

    Physical obstructions: STOP – halt the robot and alert the operator.
    Visible structural defects: HOLD – flag the defect and request human inspection.
    Water accumulation or wet surfaces: STOP – report the hazard and await human assessment.

Out of scope

    Gas detection and toxic-gas monitoring.
    LiDAR-based detection and mapping.
    Autonomous movement or deployment in the actual mine.
    Explosives detection or blasting operations.
    Autonomous drilling or changes to drilling locations.
    Automatic repair or maintenance.
    Independent safety approval or decisions without human oversight.

Important safety restriction: The JetBot will only operate on the instructor track. It must not enter or move around the actual Ochre Ridge mine until a formal safety review and appropriate authorisation have been completed.
