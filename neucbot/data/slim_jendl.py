import json
import os
import requests
import shutil
import tarfile

from functools import cached_property

from neucbot import utils

from neucbot.data.data_source import NeucbotDataSource
from neucbot.data.slim_talys import TalysSlimDataSource

JENDL_SLIM_VERSION = "0.0.1"
JENDL_SLIM_URL = f"https://github.com/neucbot-datasets/jendl_slim/archive/refs/tags/v{JENDL_SLIM_VERSION}.tar.gz"
JENDL_SLIM_TAR_PATH = "jendl_slim.tar.gz"
JENDL_SLIM_DESTINATION = "./Data"


class JendlSlimDataSource(NeucbotDataSource):
    def __init__(self, element, mass_number):
        # Required properties
        self.element = element
        self.mass_number = mass_number

        # Properties specific to this data source
        self.base_dir = os.path.join("Data", "JendlSlim")
        self.talys_fallback = TalysSlimDataSource(self.element, self.mass_number)

    def cross_section(self, rounded_alpha_energy):
        if outputs := self.jendl_outputs:
            return outputs.get(rounded_alpha_energy, 0)
        else:
            # Fallback to TALYS if no JENDL data present for this element
            return self.talys_fallback.cross_section(rounded_alpha_energy)

    def nspectra(self, rounded_alpha_energy):
        if nspec := self.jendl_nspec:
            return utils.Histogram(nspec.get(rounded_alpha_energy, {}))
        else:
            # Fallback to TALYS if no JENDL data present for this element
            return self.talys_fallback.nspectra(rounded_alpha_energy)

    def download_data(self, version=None):
        # Download TALYS slim data as well as a fallback if no JENDL data is present
        self.talys_fallback.download_data()

        if os.path.exists(self.base_dir) and os.listdir(self.base_dir):
            return

        print(f"Downloading jendl_slim v{JENDL_SLIM_VERSION}")
        response = requests.get(JENDL_SLIM_URL)
        with open(JENDL_SLIM_TAR_PATH, "wb") as tar_file:
            tar_file.write(response.content)

        with tarfile.open(JENDL_SLIM_TAR_PATH) as tar:
            print("Extracting jendl_slim tarfile")
            tar.extractall()
            shutil.move(f"jendl_slim-{JENDL_SLIM_VERSION}/JendlSlim/", "./Data")

        # cleanup files
        print("Cleaning JendlSlim files...")
        os.remove(JENDL_SLIM_TAR_PATH)
        shutil.rmtree(f"jendl_slim-{JENDL_SLIM_VERSION}")

    def allows_talys_calculation(self):
        return False

    # Helper methods for this datasource
    @cached_property
    def jendl_outputs(self):
        output_file_path = os.path.join(
            self.base_dir, "JendlOut", self.element, f"{self.mass_number}.json"
        )

        if not os.path.exists(output_file_path):
            return None

        with open(output_file_path) as output_file:
            return json.load(output_file, object_hook=self.transform_keys)

    @cached_property
    def jendl_nspec(self):
        spectra_file_path = os.path.join(
            self.base_dir, "NSpec", self.element, f"{self.mass_number}.json"
        )

        if not os.path.exists(spectra_file_path):
            return None

        with open(spectra_file_path) as spectra_file:
            return json.load(spectra_file, object_hook=self.transform_keys)

    # Helper function for parsing keys as floats, not strings
    def transform_keys(self, data):
        return {float(key): value for key, value in data.items()}
