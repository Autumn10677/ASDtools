import unittest
import numpy as np
import astropy.units as u

import ASDtools as asdt


class TestQueryFunctionality(unittest.TestCase):

    def test_database_query(self):

        # Makes three valid calls to the NIST ASD
        HeI_lines = asdt.NIST_lines(elements=["He I"])
        HeII_lines = asdt.NIST_lines(elements=["He II"])
        He_all_lines = asdt.NIST_lines(elements=["He"])

        # Checks that the dataframe contains the correct elements
        self.assertEqual(np.unique(HeI_lines.df["Element"]), ["He I"])
        self.assertEqual(np.unique(HeII_lines.df["Element"]), ["He II"])

        # Verifies that the "He" query returns both "He I" and "He II" lines
        self.assertEqual(len(np.unique(He_all_lines.df["Element"])), 2)

        # Ensures that an invalid query returns results in 'None' DataFrame
        bad_query = asdt.NIST_lines(elements=["fake element"])
        self.assertTrue(bad_query.df is None)

        # Tests that wavelength limits are allowed arguments
        wav_limited_query = asdt.NIST_lines(
            elements="H",
            lower_wavelength=300 * u.nm,
            upper_wavelength=900 * u.nm,
        )

        # Checks that the limited query return a DataFrame with a smaller size
        self.assertTrue(
            len(wav_limited_query.df) < len(asdt.NIST_lines(elements="H").df)
        )

    def test_class_functions(self):

        valid_query = asdt.NIST_lines(elements=["Li"], keep_flag_columns=True)

        # Ensures that filtering by accuracy reduces the DataFrame size
        original_length = len(valid_query.df)
        valid_query.filter_accuracy(min_acc="AA")
        self.assertTrue(len(valid_query.df) < original_length)

        # Checks that invalid accuracy string throws an error
        with self.assertRaises(ValueError):
            valid_query.filter_accuracy(min_acc="AAAA")


if __name__ == "__main__":
    unittest.main()
