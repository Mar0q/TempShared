

async def init_objectives(channel, metadata):
    # get objective services
    objchanger_service = ObjectiveChangerServiceStub(channel=channel, metadata=metadata)
    # GET THE CURRENT INFORMATION
    objectives = await objchanger_service.get_objectives(ObjectiveChangerServiceGetObjectivesRequest())

    return [objchanger_service, objectives]


async def objective_info(mic_objectives, talk = True):

    objectives = mic_objectives[1]  #extract the objectives

    # check used objective positions
    inuse_obj_positions = get_used_objective_positions(objectives)  #TODO:check that this gives an actual useful output
    #logger.info(f"Used objective positions: {used_obj_positions}")


    objectives_dict = {}    #create a dic with the objective names and the position they will be referred to

    for obj in objectives.objectives:
        objectives_dict[obj.name] = obj.position
        if talk: logger.info(f"Objective: {obj.name} - Position: {obj.position}")

    
    return [inuse_obj_positions, objectives_dict]  # returns: the positions available(not sure that's useful)

async def get_current_objective(mic_objectives, talk = True):

    objchanger_service = mic_objectives[0]
    objectives = mic_objectives[1]

    # get the current objective position and name
    pos_obj = await objchanger_service.get_position(ObjectiveChangerServiceGetPositionRequest())
    current_objective = get_objective_by_position(objectives, pos_obj.value)

    if talk:    logger.info(f"Current Objective: {current_objective.name} - Position: {current_objective.position}")

    return current_objective

async def change_objective_position(mic_objectives, new_objective_pos):

    objchanger_service = mic_objectives[0]

    out = await objchanger_service.move_to(ObjectiveChangerServiceMoveToRequest(position_index=new_objective_pos))
