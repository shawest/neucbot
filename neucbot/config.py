import sys
import shutil

from neucbot.data.raw_jendl import RawJendlDataSource as JendlRaw
from neucbot.data.raw_talys import RawTalysDataSource as TalysRaw
from neucbot.data.slim_talys import TalysSlimDataSource as TalysSlim
from neucbot.data.slim_jendl import JendlSlimDataSource as JendlSlim

ALPHA_STEP = 0.01  # MeV

DATA_SOURCE_REGISTRY = {
    "talys-raw": TalysRaw,
    "talys-slim": TalysSlim,
    "talys": TalysSlim,
    "jendl-raw": JendlRaw,
    "jendl-slim": JendlSlim,
    "jendl": JendlSlim,
}


class Config:
    def __init__(self, args):
        self.talys = args.get("talys")
        self.download = args.get("download")
        self.force_recalculation = args.get("force_recalculation")
        self.energy_loss_calculation = args.get("energy_loss")
        self.step_size = args.get("step_size", ALPHA_STEP)
        self.data_source_class = DATA_SOURCE_REGISTRY.get(
            args.get("data_source", "talys-slim")
        )
        self.output = (
            open(args.get("output"), "w") if args.get("output") else sys.stdout
        )
        self.json = args.get("json")

    def validate(self):
        # Return True if TALYS is not being run
        if not (self.talys or self.force_recalculation):
            return

        # Raise a RuntimeError if attempting to use data_source = talys-slim with
        # either --talys or --force-recalculation. Opting to use preprocessed
        # data does not allow for TALYS calculations
        if self.data_source_class != TalysRaw:
            raise RuntimeError(
                "Attempting to run TALYS calculations while using preprocessed data. Please rerun without --talys or --force-recalculation."
            )

        # If TALYS is being run, verify that the talys command is present
        if shutil.which("talys"):
            return
        else:
            raise RuntimeError(
                "Attempting to run TALYS when talys command is not available"
            )
