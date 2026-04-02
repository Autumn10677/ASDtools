import unittest
import numpy as np

import ASDtools as asdt


class TestQueryFunctionality(unittest.TestCase):

    def test_draw_aufbau_diagram(self):

        # Checks that using an impossible 'N_max' value breaks the plotting
        with self.assertRaises(np.linalg.LinAlgError):
            asdt.draw_aufbau_diagram(N_max=-1)

        # Ensures that floats throw an error when passed as 'N_max'
        with self.assertRaises(TypeError):
            asdt.draw_aufbau_diagram(N_max=5.4)

    def test_find_filling_order(self):

        # Checks that 'joined' argument works as expected
        for level in range(1, 7):

            # Only changes whether filling order is joined using '.'
            joined_filling = asdt.find_filling_order(max_level=level, joined=True)
            unjoined_filling = asdt.find_filling_order(max_level=level, joined=False)

            # Checks that the joined and unjoined filling orders are different types
            self.assertIsInstance(joined_filling, str)
            self.assertIsInstance(unjoined_filling, list)

            # Ensures that the relationship between joined / unjoined is correct
            self.assertTrue(joined_filling != unjoined_filling)
            self.assertTrue(len(joined_filling.split(".")) == len(unjoined_filling))

        # Ensures that an empty string / list is returned when appropriate
        self.assertEqual(asdt.find_filling_order(max_level=-1, joined=True), "")
        self.assertEqual(asdt.find_filling_order(max_level=-1, joined=False), [])

        # Checks that the filling order starts and ends in expected ways
        for index in range(1, 51):

            filling_order = asdt.find_filling_order(
                max_level=index,
                joined=True,
            )

            # Extracts the start and end of the filling order string
            beginning = filling_order.split(".")[0]
            ending = filling_order.split(".")[-1]

            # Ensures that '1s' and '{index}s' start / end the filling order string
            self.assertEqual(beginning, f"1s")
            self.assertEqual(ending, f"{index}s")

    def test_find_electronic_config(self):

        # Makes three valid calls to the NIST ASD
        # Ar_lines = asdt.NIST_lines(elements=["H"])

        config_dict = {
            "H I": "1s1",
            "He I": "1s2",
            "Li I": "1s2.2s1",
            "Bi I": "1s2.2s2.2p6.3s2.3p6.4s2.3d10.4p6.5s2.4d10.5p6.6s2.4f14.5d10.6p3",
        }

        # Tests the known electronic configurations of a few elements
        for key, value in config_dict.items():
            config = asdt.find_electronic_config(key)
            self.assertEqual(config, value)

        # Ensures the hydrogenic configuration is returned for highly ionized element
        self.assertEqual(
            asdt.find_electronic_config("H I"),
            asdt.find_electronic_config("Bi LXXXIII"),
        )

        # Checks that the 'abbreviate' argument works as expected
        self.assertTrue("[Xe]" in asdt.find_electronic_config("Bi I", abbreviate=True))

        # If a fake element is provided, a ValueError should be raised
        with self.assertRaises(ValueError):
            _ = asdt.find_electronic_config("Fake Element")

        # If the ionization state is impossible, 'N/A' should be returned
        self.assertEqual(asdt.find_electronic_config("He III"), "N/A")

    def test_microstate_matrix_from_config(self):

        # Loads the state matrix for hydrogen
        HI_config = asdt.find_electronic_config("H I")
        hydrogenic_state_matrix, _ = asdt.microstate_matrix_from_config(HI_config)

        # Every hydrogenic element should have the same state matrix
        for element in ["He II", "Li III", "Be IV", "Bi LXXXIII"]:
            config = asdt.find_electronic_config(element)
            state_matrix, _ = asdt.microstate_matrix_from_config(config)
            self.assertTrue(np.array_equal(state_matrix, hydrogenic_state_matrix))

        # There is not a special check that the configuration is valid
        with self.assertRaises(ValueError):
            asdt.microstate_matrix_from_config("Fake Config")

    def test_is_subshell_filled(self):

        # Loading in extra rare orbitals for testing purposes
        orbitals = ["s", "p", "d", "f"] + [chr(ord("g") + i) for i in range(6)]
        electron_capacity = [2 * (2 * l + 1) for l in range(len(orbitals))]

        # Iterates over each subshell + capacity limit
        for orbital, capacity in zip(orbitals, electron_capacity):

            for integer in range(1, 40):

                # Should only return 'True' when subshell is exactly filled
                if (integer < capacity) or (integer > capacity):
                    self.assertFalse(asdt.is_subshell_filled(f"10{orbital}{integer}"))
                else:
                    self.assertTrue(asdt.is_subshell_filled(f"10{orbital}{integer}"))


if __name__ == "__main__":
    unittest.main()
