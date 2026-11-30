import os
import re
import json
import subprocess
import shutil

from neucbot.data.raw_talys import (
    ISOTOPES_DIR,
    mb_to_cm2,
    MeV_to_keV,
)

JENDL_OUT_JSON_PATH = "./Data/JendlSlim/JendlOut/"
JENDL_NSPEC_JSON_PATH = "./Data/JendlSlim/NSpec/"

UNPROCESSED_ELEMENTS = []


class JendlPreprocessor:
    def __init__(self, element):
        self.element = element

        # Input Directories
        self.base_dir = os.path.join(ISOTOPES_DIR, element)

        # Preprocessing Output Directories
        self.preproc_jendl_out_dir = os.path.join(JENDL_OUT_JSON_PATH, self.element)
        self.preproc_jendl_nspec_dir = os.path.join(JENDL_NSPEC_JSON_PATH, self.element)
        os.makedirs(self.preproc_jendl_out_dir, exist_ok=True)
        os.makedirs(self.preproc_jendl_nspec_dir, exist_ok=True)

    # Preprocessing File Output paths
    def preproc_jendl_out_filepath(self, mass_number):
        return os.path.join(JENDL_OUT_JSON_PATH, self.element, f"{mass_number}.json")

    def preproc_jendl_nspec_filepath(self, mass_number):
        return os.path.join(JENDL_NSPEC_JSON_PATH, self.element, f"{mass_number}.json")

    # JENDL complete data methods
    def download_if_not_present(self):
        if not os.path.exists(f"./Data/Isotopes/{self.element}"):
            print("Downloading JENDL outputs for:", self.element)
            subprocess.call(
                f"./Scripts/download_jendl_data.sh {self.element}", shell=True
            )
        else:
            print(f"Data already exists for {self.element}")

    def clean_isotope_data(self):
        if os.path.exists(self.base_dir):
            shutil.rmtree(self.base_dir)

    def processed_files_exist(self):
        jendl_out_exists = os.path.exists(self.preproc_jendl_out_dir) and os.listdir(
            self.preproc_jendl_out_dir
        )
        jendl_nspec_exists = os.path.exists(
            self.preproc_jendl_nspec_dir
        ) and os.listdir(self.preproc_jendl_nspec_dir)

        return jendl_out_exists and jendl_nspec_exists

    def jendl_data_dir(self, mass_number):
        return os.path.join(
            self.base_dir, f"{self.element}{mass_number}", "JendlOut", "MT4"
        )

    # Preprocessing methods
    def process_jendl_nspec(self, mass_number):
        spectra = {}

        jendl_data_dir = self.jendl_data_dir(mass_number)
        print(jendl_data_dir)

        # If no JENDL data exists for this element, just return
        if not os.path.exists(jendl_data_dir):
            UNPROCESSED_ELEMENTS.append(self.element + str(mass_number))
            return

        with os.scandir(jendl_data_dir) as files:
            for file in files:
                if file.is_file() and file.name.startswith("outputE"):
                    rounded_energy = float(file.name.removeprefix("outputE"))

                    energy_spec = {}

                    file_path = os.path.join(jendl_data_dir, file.name)

                    with open(file_path, "r") as output_file:
                        for spec in [line.split() for line in output_file.readlines()]:
                            if spec == [] or spec[0] == "EMPTY":
                                break
                            elif spec[0][0] == "#":
                                continue

                            energy = int(float(spec[0]) * MeV_to_keV)
                            sigma = float(spec[1]) * mb_to_cm2 / MeV_to_keV

                            energy_spec[energy] = sigma

                    spectra[rounded_energy] = energy_spec

        with open(self.preproc_jendl_nspec_filepath(mass_number), "w") as out_file:
            json.dump(spectra, out_file, sort_keys=True, indent=2)

    def process_jendl_out(self, mass_number):
        cross_sections = {}

        jendl_data_dir = self.jendl_data_dir(mass_number)

        if not os.path.exists(jendl_data_dir):
            UNPROCESSED_ELEMENTS.append(self.element + str(mass_number))
            return

        file_path = os.path.join(jendl_data_dir, "cross-section")

        with open(file_path, "r") as output_file:
            for cross_section in [line.split() for line in output_file.readlines()]:
                if cross_section == [] or cross_section[0][0] == "#":
                    continue

                energy = float(cross_section[0])
                sigma = float(cross_section[1]) * mb_to_cm2

                cross_sections[energy] = sigma

        with open(self.preproc_jendl_out_filepath(mass_number), "w") as out_file:
            json.dump(cross_sections, out_file, sort_keys=True, indent=2)
