CXX      := g++
CXXFLAGS := -std=c++17 -Wall -Wextra -O2
SRC      := src/main.cpp src/Repository.cpp src/FileUtils.cpp

all: minigit test_dsa

minigit: $(SRC) $(wildcard src/*.h)
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)

test_dsa: tests/test_dsa.cpp src/FileUtils.cpp $(wildcard src/*.h)
	$(CXX) $(CXXFLAGS) -Isrc -o $@ tests/test_dsa.cpp src/FileUtils.cpp

test: all
	./test_dsa
	bash tests/run_demo.sh ./minigit

clean:
	rm -f minigit test_dsa

.PHONY: all test clean
