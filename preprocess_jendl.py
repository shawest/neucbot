import json

from preprocessing import jendl

with open("./neucbot/elements.json", "r") as file:
    isotopesMap = json.load(file)


if __name__ == "__main__":
    for element, isoMap in isotopesMap.items():
        preproc = jendl.JendlPreprocessor(element)

        # Skip if already preprocessed
        if preproc.processed_files_exist():
            print("Already computed for ", element)
            continue

        # Download complete JENDL data if not present
        preproc.download_if_not_present()

        # Perform preprocessing
        for mass_number in isoMap:
            print("Processing JENDL outputs for:", element, mass_number)
            preproc.process_jendl_out(mass_number)
            preproc.process_jendl_nspec(mass_number)

        # Clean up complete JENDL data to free up disk space
        preproc.clean_isotope_data()
