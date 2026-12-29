#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <span>
#include <string>
#include <vector>
using namespace std;
constexpr int N = 1725, S = 558, D = 657, E = 14;
constexpr int EXT[E] = {1171, 89,  159, 103,  1297, 1672, 1005,
                        82,   945, 650, 1393, 175,  1591, 1349};
constexpr int CLK = 1171, RDY = 89, RES = 159, RW = 1156, SYNC = 539;
constexpr int AB[] = {268, 451, 1340, 211, 435,  736, 887, 1493,
                      230, 148, 1443, 399, 1237, 349, 672, 195};
constexpr int DB[] = {1005, 82, 945, 650, 1393, 175, 1591, 1349};
constexpr int REG[] = {737,  1234, 978, 162, 727,  858, 1136, 1653, 1216, 98,
                       1,    1648, 85,  589, 448,  777, 64,   1148, 573,  305,
                       989,  615,  115, 843, 1403, 183, 81,   1532, 1702, 1098,
                       1212, 1435, 32,  627, 1553, 348, 1625, 69};
constexpr int FLAGS[] = {32, 627, 1553, 348, 1625, 69};
