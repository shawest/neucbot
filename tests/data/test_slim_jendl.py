import pytest

from unittest import TestCase
from unittest.mock import call, mock_open, patch

from neucbot.data.slim_jendl import (
    JendlSlimDataSource,
    JENDL_SLIM_URL,
    JENDL_SLIM_TAR_PATH,
)

from neucbot.data.slim_talys import TalysSlimDataSource

from neucbot.utils import Histogram

ALPHA_TO_CROSS_SECTIONS = {
    "1.0": 9.15574e-29,
    "1.01": 1.01569e-28,
    "1.02": 1.12489e-28,
    "1.03": 1.24378e-28,
    "1.04": 1.3730300000000002e-28,
    "1.05": 1.51335e-28,
}

ALPHA_TO_NSPECTRA = {
    1.0: {
        100: 4.11934e-33,
        200: 4.641829999999999e-33,
        300: 5.2085800000000005e-33,
        400: 5.819920000000001e-33,
        500: 6.47565e-33,
    }
}


class TestJendlSlimDataSource(TestCase):
    def setUp(self):
        self.data_source = JendlSlimDataSource("C", 13)

    # -------------------------------------------------------------
    # Tests for methods defined by NeucbotDataSource abstract class
    # -------------------------------------------------------------

    # JendlSlimDataSource#cross_section
    @patch("json.load", return_value=ALPHA_TO_CROSS_SECTIONS)
    @patch("os.path.exists", return_value=True)
    def test_cross_section(self, mock_exists, mock_load):
        with patch("builtins.open", mock_open()):
            for alpha, cross_section in ALPHA_TO_CROSS_SECTIONS.items():
                assert self.data_source.cross_section(alpha) == cross_section

    @patch.object(TalysSlimDataSource, "talys_outputs", new=ALPHA_TO_CROSS_SECTIONS)
    @patch("os.path.exists", return_value=False)
    def test_cross_section_no_jendl_data_talys_fallback(self, mock_exists):
        with patch("builtins.open", mock_open()):
            for alpha, cross_section in ALPHA_TO_CROSS_SECTIONS.items():
                assert self.data_source.cross_section(alpha) == cross_section

    @patch.object(TalysSlimDataSource, "talys_outputs", new={})
    @patch("os.path.exists", return_value=False)
    def test_cross_section_not_found(self, mock_exists):
        with patch("builtins.open", mock_open()):
            assert self.data_source.cross_section(1.0) == 0

    # JendlSlimDataSource#nspectra
    @patch("json.load", return_value=ALPHA_TO_NSPECTRA)
    @patch("os.path.exists", return_value=True)
    def test_nspectra(self, mock_exists, mock_load):
        with patch("builtins.open", mock_open()):
            assert self.data_source.nspectra(1.0).to_dict() == ALPHA_TO_NSPECTRA.get(
                1.0
            )

    @patch.object(
        TalysSlimDataSource,
        "nspectra",
        return_value=Histogram(ALPHA_TO_NSPECTRA.get(1.0)),
    )
    @patch("os.path.exists", return_value=False)
    def test_nspectra_energy_not_found_talys_fallback(self, mock_exists, mock_nspectra):
        with patch("builtins.open", mock_open()):
            assert self.data_source.nspectra(1.0).to_dict() == ALPHA_TO_NSPECTRA.get(
                1.0
            )

    @patch.object(TalysSlimDataSource, "nspectra", return_value=Histogram())
    @patch("os.path.exists", return_value=False)
    def test_nspectra_energy_not_found(self, mock_exists, mock_nspectra):
        with patch("builtins.open", mock_open()):
            assert self.data_source.nspectra(1.0).to_dict() == {}

    # JendlSlimDataSource#download_data
    @patch("shutil.rmtree")
    @patch("os.remove")
    @patch("shutil.move")
    @patch("tarfile.TarFile.extractall")
    @patch("tarfile.open")
    @patch("requests.get")
    @patch("os.listdir", return_value=False)
    @patch("os.path.exists", return_value=True)
    @patch.object(TalysSlimDataSource, "download_data")
    def test_download_data_no_existing_data(
        self,
        mock_talys_download,
        mock_exists,
        mock_listdir,
        mock_get,
        mock_taropen,
        mock_extractall,
        mock_move,
        mock_remove,
        mock_rmtree,
    ):
        with patch("builtins.open", mock_open()):
            self.data_source.download_data()
            mock_talys_download.assert_has_calls([call()])
            mock_exists.assert_has_calls([call("Data/JendlSlim")])
            mock_listdir.assert_has_calls([call("Data/JendlSlim")])
            mock_get.assert_has_calls([call(JENDL_SLIM_URL)])
            mock_taropen.assert_has_calls([call(JENDL_SLIM_TAR_PATH)])

    @patch("os.listdir", return_value=True)
    @patch("os.path.exists", return_value=True)
    @patch.object(TalysSlimDataSource, "download_data")
    def test_download_data_existing_data_found(
        self, mock_talys_download, mock_exists, mock_listdir
    ):
        self.data_source.download_data()
        mock_talys_download.assert_has_calls([call()])
        mock_exists.assert_has_calls([call("Data/JendlSlim")])
        mock_listdir.assert_has_calls([call("Data/JendlSlim")])

    # JendlSlimDataSource#allows_talys_calculation
    def test_allows_talys_calculation(self):
        assert self.data_source.allows_talys_calculation() == False

    # ----------------------------------------
    # Tests for source-specific helper methods
    # ----------------------------------------
    # JendlSlimDataSource#jendl_outputs
    @patch("json.load", return_value=ALPHA_TO_CROSS_SECTIONS)
    @patch("os.path.exists", return_value=True)
    def test_jendl_outputs(self, mock_exists, mock_load):
        with patch("builtins.open", mock_open()):
            assert self.data_source.jendl_outputs == ALPHA_TO_CROSS_SECTIONS

    # JendlSlimDataSource#jendl_nspec
    @patch("json.load", return_value=ALPHA_TO_NSPECTRA)
    @patch("os.path.exists", return_value=True)
    def test_jendl_nspec(self, mock_exists, mock_load):
        with patch("builtins.open", mock_open()):
            assert self.data_source.jendl_nspec == ALPHA_TO_NSPECTRA

    # JendlSlimDataSource#transform_keys
    def test_transform_keys(self):
        assert self.data_source.transform_keys(ALPHA_TO_CROSS_SECTIONS) == {
            1.0: 9.15574e-29,
            1.01: 1.01569e-28,
            1.02: 1.12489e-28,
            1.03: 1.24378e-28,
            1.04: 1.3730300000000002e-28,
            1.05: 1.51335e-28,
        }
