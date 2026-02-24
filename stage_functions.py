async def init_stage(channel, metadata):
    # get stage service
    simple_stage_service = StageServiceStub(channel=channel, metadata=metadata)

    return simple_stage_service


async def get_stage_position(mic_stage, talk = True):
    # get the stage positions in [m]
    posXY = await mic_stage.get_position(StageServiceGetPositionRequest())
    if talk: logger.info(f"Stage XY Position: {np.round(posXY.x * 1e6, 2)} - {np.round(posXY.y * 1e6, 2)} [micron]")

    return posXY


async def change_stage_position_absolute(mic_stage, new_position_x, new_position_y, talk = True):
    # Move stage to new position
    await mic_stage.move_to(StageServiceMoveToRequest(x=new_position_x, y=new_position_y))

    new_posXY = await get_stage_position(mic_stage, talk = talk)
    return new_posXY


async def change_stage_position_difference(mic_stage, dx, dy, talk = True):
    '''
    Input:
    dx,dy = movement of stage in micrometers
    '''
    if talk: logger.info(f"Stage XY Position initial: {np.round(init_pos.x * 1e6, 2)} - {np.round(init_pos.y * 1e6, 2)} [micron]")

    #calculate new position
    init_pos = await get_stage_position(mic_stage, talk = False)
    new_position_x = init_pos.x + (dx * 1e-6)
    new_position_y = init_pos.y + (dy * 1e-6)
    
    # Move stage to new position
    
    await mic_stage.move_to(StageServiceMoveToRequest(x=new_position_x, y=new_position_y))

    new_posXY = await get_stage_position(mic_stage, talk = talk)

    return new_posXY