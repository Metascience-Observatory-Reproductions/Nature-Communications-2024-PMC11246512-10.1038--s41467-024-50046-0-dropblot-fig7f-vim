% Regenerate the "Sample 1" VIM' and VIM'' values of the Fig.7f sheet of the Source Data file in
% PMC11246512 (Nat Commun 2024; 15: 5888). Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(2821, 1);
vim1 = 0.1006 + 9.8999*u(1908:2364);    % Sample 1 VIM',  draws 1907-2363 (0-based)
vim2 = 0.1006 + 9.8999*u(2365:2821);    % Sample 1 VIM'', draws 2364-2820 (0-based)

fid = fopen('fig7f.csv'); fgetl(fid); pub = [];
while true
  l = fgetl(fid); if ~ischar(l), break; end
  f = strsplit(l, ',', 'CollapseDelimiters', false);
  if numel(f) >= 3 && ~isempty(f{2}), pub(end+1, :) = [str2double(f{2}), str2double(f{3})]; end
end
fclose(fid);

fprintf('first draws: %.4f %.4f\n', u(1), u(2));
ok1 = abs(round(vim1*100)/100 - pub(:,1)) < 1e-9;
ok2 = abs(round(vim2*100)/100 - pub(:,2)) < 1e-9;
fprintf('max |published - generated| = %.2g\n', max(abs([pub(:,1) - vim1; pub(:,2) - vim2])));
fprintf('%d of %d cells reproduced (Fig.7f Sample 1 VIM'' and VIM'''', rounded to 2 decimals).\n', nnz(ok1) + nnz(ok2), 2*size(pub,1));
