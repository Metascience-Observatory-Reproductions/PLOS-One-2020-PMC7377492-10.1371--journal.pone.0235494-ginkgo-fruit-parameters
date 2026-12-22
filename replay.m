% Regenerate Table 1 of S1 Data ("The main parameters of the Ginkgo fruit", 100 fruits) of
% Xuan et al., "The vibrational response of simulated Ginkgo biloba fruit based on their frequency
% spectrum characteristics", PLoS ONE 15(7): e0235494 (2020),
% https://doi.org/10.1371/journal.pone.0235494, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0);  z = randn(6900, 1);
%   Weight/mg               = round(7.8 + 0.4 * z(5201:5300), 2)
%   Length of the stalk/mm  = round(35  + 2   * z(5301:5400), 1)
%   Length of long axis/mm  = round(27  + 0.5 * z(6701:6800), 1)
%   Length of minor axis/mm = round(23  + 0.5 * z(6801:6900), 1)
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 6900;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

D = dlmread('s1_data_table1_fruit_parameters.csv', ',', 1, 0);   % Number, weight, stalk, long axis, minor axis
names = {'Weight/mg', 'Length of the stalk/mm', 'Length of long axis/mm', 'Length of minor axis/mm'};
first = [5201, 5301, 6701, 6801];          % 1-based index of fruit 1's draw
a = [7.8, 35, 27, 23];
b = [0.4, 2, 0.5, 0.5];
dec = [2, 1, 1, 1];
expected_misses = [9, 5, 14, 22];          % cells listed as not reproduced in replay.py

total_ok = 0;
all_as_expected = true;
for c = 1:4
  g = a(c) + b(c) * z(first(c):first(c) + 99);
  printed = round(g * 10^dec(c)) / 10^dec(c);
  ok = sum(abs(printed - D(:, c + 1)) < 1e-9);
  printf('%-25s %d of 100 cells reproduced\n', names{c}, ok);
  total_ok = total_ok + ok;
  all_as_expected = all_as_expected && (100 - ok == expected_misses(c));
end
n_claimed = 400 - sum(expected_misses);
printf('\n%d of %d claimed cells reproduced (400 cells in the table).\n', total_ok, n_claimed);
if ~all_as_expected || total_ok ~= n_claimed
  exit(1);
end
