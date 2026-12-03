#!/bin/bash

run_diff() {
  TEST_FILE=$1
  TARGET_FILE=$2

  diff $TEST_FILE $TARGET_FILE

  if [ $? -eq 1 ]; then
    echo
    echo "Test failed" >&2
    echo
    rm $TEST_FILE

    exit 1
  else
    echo
    echo "Test passed"
    echo
    rm $TEST_FILE
  fi
}

run_alpha_test() {
  MATERIAL=$1
  ALPHALIST=$2
  TEST_FILE=$3

  shift 3

  EXTRA_ARGS=("$@")

  echo "Materials/$MATERIAL.dat"
  echo "AlphaLists/$ALPHALIST.dat"
  echo

  python3 ./neucbot.py -m Materials/$MATERIAL.dat -l AlphaLists/$ALPHALIST.dat -o tmp-test-file.txt $EXTRA_ARGS
  run_diff tmp-test-file.txt tests/integration_tests/$TEST_FILE
}

run_chain_test() {
  MATERIAL=$1
  CHAIN=$2
  TEST_FILE=$3

  shift 3

  EXTRA_ARGS=("$@")

  echo "Materials/$MATERIAL.dat"
  echo "Chains/$CHAIN.dat"
  echo

  python3 ./neucbot.py -m Materials/$MATERIAL.dat -c Chains/$CHAIN.dat -o tmp-test-file.txt $EXTRA_ARGS
  run_diff tmp-test-file.txt tests/integration_tests/$TEST_FILE
}

echo "###############################"
echo "# ChainList Calculation Tests #"
echo "###############################"

run_chain_test "Acrylic" "Th232Chain" "acrylic-th232-chain.txt"
run_chain_test "Acrylic" "U235Chain" "acrylic-u235-chain.txt"
run_chain_test "Acrylic" "U238lowerChain" "acrylic-u238-chain.txt"


echo "###############################"
echo "# AlphaList Calculation Tests #"
echo "###############################"

run_alpha_test "Acrylic" "Rn220Alphas" "acrylic-rn220-alphalist.txt"
run_alpha_test "Acrylic" "Bi212Alphas" "acrylic-bi212-alphalist.txt"
run_alpha_test "Brass" "Bi212Alphas" "brass-bi212-alphalist.txt"
run_alpha_test "Copper" "Rn220Alphas" "copper-rn220-alphalist.txt"

echo "#################################"
echo "# Energy Loss Calculation Tests #"
echo "#################################"

run_alpha_test "Acrylic" "Bi212Alphas" "acrylic-bi212-alphalist.txt" "--energy-loss"
run_chain_test "Acrylic" "Th232Chain" "acrylic-th232-chain.txt" "--energy-loss"


echo "########################"
echo "# TALYS Raw Data Tests #"
echo "########################"

run_alpha_test "Acrylic" "Bi212Alphas" "acrylic-bi212-alphalist.txt" "-d v2 --data-source talys-raw"

echo "########################"
echo "# JENDL Raw Data Tests #"
echo "########################"

run_alpha_test "Acrylic" "Bi212Alphas" "acrylic-bi212-alphalist-jendl.txt" "--data-source jendl-raw"

# This test captures the fallback to TALYS data if JENDL data is not available
# Brass consists of Cu and Zn, which don't have JENDL data. With no TALYS fallback,
# the output would be all zeros. This validates that non-zero output
run_alpha_test "Brass" "Bi212Alphas" "brass-bi212-alphalist.txt" "--data-source jendl-raw"

echo "#########################"
echo "# JENDL Slim Data Tests #"
echo "#########################"

run_alpha_test "Acrylic" "Bi212Alphas" "acrylic-bi212-alphalist-jendl.txt" "--data-source jendl-slim"

# This test captures the fallback to TALYS data if JENDL data is not available
# Brass consists of Cu and Zn, which don't have JENDL data. With no TALYS fallback,
# the output would be all zeros. This validates that non-zero output
run_alpha_test "Brass" "Bi212Alphas" "brass-bi212-alphalist.txt" "--data-source jendl-slim"

############################
# TALYS Recalculation Test #
############################

# echo
# echo "Running test with TALYS..."
# echo "--------------------------"
# echo "Materials/Acrylic.dat"
# echo "AlphaLists/Bi212Alphas.dat"
# echo "DATA SOURCE: talys-raw"
# echo

# echo "Removing subset of TALYS files..."
# rm Data/Isotopes/C/C12/TalysOut/outputE0.0*
# rm Data/Isotopes/C/C12/NSpectra/nspec000.0*

# echo "Running neucbot.py with -t enabled..."
# python3 ./neucbot.py -m Materials/Acrylic.dat -l AlphaLists/Bi212Alphas.dat -d v2  -t --data-source talys-raw

# # Since ./neucbot.py prints TALYS information when it is enabled, the output file won't be exactly the same.
# # The run above downloads the missing files from TALYS and this subsequent run
# # verifies the output.
# echo "Running neucbot.py to verify successful TALYS download..."
# python3 ./neucbot.py -m Materials/Acrylic.dat -l AlphaLists/Bi212Alphas.dat -d v2 -o tmp-acrylic-bi212-alphalist.txt --data-source talys-raw
# diff tmp-acrylic-bi212-alphalist.txt tests/integration_tests/acrylic-bi212-alphalist.txt

# if [ $? -eq 1 ]; then
#   echo
#   echo "Test failed" >&2
#   echo
#   rm tmp-acrylic-bi212-alphalist.txt

#   exit 1
# else
#   echo
#   echo "Test passed"
#   echo
#   rm tmp-acrylic-bi212-alphalist.txt
# fi


echo "All tests passed, no regressions introduced."

