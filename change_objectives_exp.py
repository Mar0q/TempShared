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


from ZenAPI.imports.general_imports import *

from ZenAPI.imports.objectives_imports import *
from ZenAPI.imports.stage_imports import *

from ZenAPI.functions.objectives_functions import *
from ZenAPI.functions.stage_functions import *



async def main(args):

    channel, metadata = await mic_init(args)
    
    #initialise the microscope services
    mic_objectives = await init_objectives(channel, metadata)   #create the objectives

    mic_stage = await init_stage(channel, metadata)
    
   
    logger.info("----------------------- Available Objectives  -----------------------")

    available_objs = await objective_info(mic_objectives)[1]
    logger.info(available_objs) #print out the available objectives
    
    
    #### GET CURRENT INFO

   
    obj_initial_position = await get_current_objective(mic_objectives).position
    stage_initial_position = await get_stage_position(mic_stage)


    logger.info("----------------------- Move to ROI  -----------------------")

    #### Change Objective

    # move to a new objective position
    obj_new_position = 3

    await change_objective_position(mic_objectives, obj_new_position)
    
    await get_current_objective(mic_objectives)

    #### Move Stage

    # determine new position in [um]
    dx =  1 * 500 
    dy = -1 * 1000 

    new_posXY = await change_stage_position_difference(mic_stage, dx, dy)

    
    #wait to be able to see the difference
    #TODO  should smart (cause its quicker) autofocus (FROM THE SWAF file)
    logger.info("Waiting for 3 seconds...")
    time.sleep(3)


    logger.info("------------------ Move Back to OG State -----------------------")

    #### Change Objective 

    # move back to initial objective position
    await change_objective_position(mic_objectives, obj_initial_position)
    await get_current_objective(mic_objectives)


    #### Move Stage
    # move back to initial position
    new_posXY = await change_stage_position_absolute(mic_stage, stage_initial_position.x, stage_initial_position.y)

    # close the channel
    channel.close()


if __name__ == "__main__":
    # create logger
    logger = set_logging()

    # run the main function
    asyncio.run(main(sys.argv))
