import asyncio
from pathlib import Path
import sys
import time
import numpy as np

# from typing import List
from zen_api_utils.misc import set_logging, initialize_zenapi


# Get the directory where the current script is located
script_dir = Path(__file__).parent

# Build the path to config.ini relative to the script
config_path = script_dir / "config.ini"


async def mic_init(args):

    print(args) #TODO Remove this, i just wanna see what it actually takes

    # get the gRPC channel and the metadata
    channel, metadata = initialize_zenapi(config_path)