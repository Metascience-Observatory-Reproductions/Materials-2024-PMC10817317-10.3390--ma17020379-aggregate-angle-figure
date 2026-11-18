% Regenerate the 500 angles plotted in Figure 3a and compare them with the figure.
% Runs in MATLAB and in GNU Octave. MATLAB's default stream (rng('default'), seed 5489) is
% NumPy's RandomState(5489); Octave loads that state from mt19937_seed5489_state.txt.
tol = 0.25;      % degrees: the PDF stores marker positions on a 0.03 pt grid (about 0.14 degrees)
skip = 15936;    % draws discarded after seeding
n = 500;

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
rand(skip, 1);
generated = 360 * rand(n, 1);

d = dlmread([pwd() filesep() 'Materials-2024-PMC10817317-10.3390--ma17020379-aggregate-angle-figure.csv'], ',', 1, 0);   % columns: control point, angle, marker x, marker y
published = d(:, 2);
diff = published - generated;
ok = sum(abs(diff) <= tol);
fprintf('largest |published - generated| = %.3f degrees\n', max(abs(diff)));
fprintf('%d of %d plotted angles reproduced within %.2f degrees in MATLAB/Octave\n', ok, n, tol);
if ok ~= n
  exit(1);
end
