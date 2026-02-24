# -*- coding: utf-8 -*-

#################################################################
# File        : zenapi_objectivechanger.py
# Author      : SRh
# Institution : Carl Zeiss Microscopy GmbH
#
#
# Copyright(c) 2025 Carl Zeiss AG, Germany. All Rights Reserved.
#
# Permission is granted to use, modify and distribute this code,
# as long as this copyright notice remains part of the code.
#################################################################

import asyncio
from pathlib import Path
import sys
import time
import numpy as np

# from typing import List
from zen_api_utils.misc import set_logging, initialize_zenapi

from zen_api_utils.objective import (
    get_used_objective_positions,
    get_objective_by_position
)

# import the auto-generated python modules
from zen_api.lm.hardware.v2 import (
    ObjectiveChangerServiceStub,
    ObjectiveChangerServiceGetPositionRequest,
    ObjectiveChangerServiceMoveToRequest,
    ObjectiveChangerServiceGetObjectivesRequest
)

# Import custom stage helper functions
from zen_api_utils.stage import (
    get_stageXY_position_simple,
    move_to_stageXY_position_simple,
    StageXYPosition
)

# import the auto-generated python modules
from zen_api.lm.hardware.v2 import (
    StageServiceStub,
    StageServiceGetPositionRequest,
    StageServiceMoveToRequest,
)

# Get the directory where the current script is located
script_dir = Path(__file__).parent

# Build the path to config.ini relative to the script
config_path = script_dir / "config.ini"


async def main(args):

    # get the gRPC channel and the metadata
    channel, metadata = initialize_zenapi(config_path)

    # get objective services
    objchanger_service = ObjectiveChangerServiceStub(channel=channel, metadata=metadata)
    # get stage service
    simple_stage_service = StageServiceStub(channel=channel, metadata=metadata)

    # GET THE CURRENT INFORMATION
    objectives = await objchanger_service.get_objectives(ObjectiveChangerServiceGetObjectivesRequest())
    

    logger.info("----------------------- Available Objectives  -----------------------")

    # check used positions
    used_obj_positions = get_used_objective_positions(objectives)
    logger.info(f"Used objective positions: {used_obj_positions}")

    for obj in objectives.objectives:
        logger.info(f"Objective: {obj.name} - Position: {obj.position}")

    
    #### GET CURRENT INFO

    # get the current objective position and name
    pos_obj = await objchanger_service.get_position(ObjectiveChangerServiceGetPositionRequest())
    current_objective = get_objective_by_position(objectives, pos_obj.value)
    logger.info(f"Current Objective: {current_objective.name} Position: {current_objective.position}")
    obj_initial_position = current_objective.position

    # get the initial stage positions in [m]
    posXY = await simple_stage_service.get_position(StageServiceGetPositionRequest())
    logger.info(f"Stage XY Position initial: {np.round(posXY.x * 1e6, 2)} - {np.round(posXY.y * 1e6, 2)} [micron]")


    logger.info("----------------------- Move to ROI  -----------------------")

    #### Change Objective

    # move to a new objective position
    obj_new_position = 3
    out = await objchanger_service.move_to(ObjectiveChangerServiceMoveToRequest(position_index=obj_new_position))
    current_objective = get_objective_by_position(objectives, obj_new_position)
    logger.info(f"Current Objective: {current_objective.name} Position: {current_objective.position}")

    #### Move Stage

    # determine new position in [m]
    dx =  1 * 500 * 1e-6
    dy = -1 * 1000 * 1e-6
    new_posx, new_posy = posXY.x + dx, posXY.y + dy

    # Move to new position
    await simple_stage_service.move_to(StageServiceMoveToRequest(x=new_posx, y=new_posy))
    new_posXY = await simple_stage_service.get_position(StageServiceGetPositionRequest())
    logger.info(f"Stage XY Position new: {np.round(new_posXY.x * 1e6, 2)} - {np.round(new_posXY.y * 1e6, 2)} [micron]")

    
    #wait to be able to see the difference
    #TODO  should smart (cause its quicker) autofocus (FROM THE SWAF file)
    logger.info("Waiting for 3 seconds...")
    time.sleep(3)


    logger.info("------------------ Move Back to OG State -----------------------")

    #### Change Objective 

    # move back to initial objective position
    out = await objchanger_service.move_to(ObjectiveChangerServiceMoveToRequest(position_index=obj_initial_position))
    current_objective = get_objective_by_position(objectives, obj_initial_position)
    logger.info(f"Current Objective: {current_objective.name} Position: {current_objective.position}")

    #### Move Stage
    # move back to initial position
    await simple_stage_service.move_to(StageServiceMoveToRequest(x=posXY.x, y=posXY.y))
    posXY = await simple_stage_service.get_position(StageServiceGetPositionRequest())
    logger.info(f"Stage XY Position end: {np.round(posXY.x * 1e6, 2)} - {np.round(posXY.y * 1e6, 2)} [micron]")

    # close the channel
    channel.close()


if __name__ == "__main__":
    # create logger
    logger = set_logging()

    # run the main function
    asyncio.run(main(sys.argv))
