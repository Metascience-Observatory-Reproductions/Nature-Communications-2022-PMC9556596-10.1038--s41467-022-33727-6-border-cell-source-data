% Regenerate the Source Data cells of Zhou et al. 2022 (Nat Commun 13:6014) from MATLAB's default
% random stream. Runs in MATLAB and in GNU Octave. Reads source_data.csv (published cells) and
% recipe.csv (which stream positions give which cells); see replay.py for the recipe kinds.
% Counts the 'block' and 'derived' cells; 'offset' and 'derived_offset' cells are reported separately.
if exist('OCTAVE_VERSION', 'builtin')
    rand('state', load('mt19937_seed5489_state.txt'));    % MATLAB default stream = MT19937 seed 5489
else
    rng('default');
end
u = rand(50000, 1);                                       % position k is u(k+1)

% ---- published cells: key = sheet|column|row
pub = containers.Map('KeyType', 'char', 'ValueType', 'double');
fid = fopen('source_data.csv', 'r');
fgetl(fid);
while true
    ln = fgetl(fid);
    if ~ischar(ln), break; end
    f = strsplit(ln, ',', 'CollapseDelimiters', false);
    col = regexprep(f{2}, '[0-9]', '');
    pub([f{1} '|' col '|' f{3}]) = str2double(f{6});
end
fclose(fid);

dec6 = {'fig1 j', 'sfig1 d'};                             % sheets printed to 6 decimals; others 15 significant digits
n_gen = 0; ok_gen = 0; n_der = 0; ok_der = 0; n_shift = 0; ok_shift = 0;
fid = fopen('recipe.csv', 'r');
fgetl(fid);
while true
    ln = fgetl(fid);
    if ~ischar(ln), break; end
    f = strsplit(ln, ',', 'CollapseDelimiters', false);
    kind = f{1}; sheet = f{2}; col = f{3};
    r0 = str2double(f{4}); r1 = str2double(f{5});
    delta = 0; if ~isempty(f{9}), delta = str2double(f{9}); end
    for row = r0:r1
        p = pub([sheet '|' col '|' num2str(row)]);
        if strcmp(kind, 'block') || strcmp(kind, 'offset')
            gen = str2double(f{7}) + str2double(f{8}) * u(str2double(f{6}) + (row - r0) + 1);
            target = gen + delta;
        else
            srcs = strsplit(f{10}, ';');
            s = 0;
            for i = 1:numel(srcs)
                v = pub([sheet '|' srcs{i} '|' num2str(row)]);
                if strcmp(f{11}, 'r9'), v = round(v * 1e9) / 1e9; end
                s = s + v;
            end
            gen = 1 - s;
            target = gen + delta;
        end
        % tolerance: 6 decimals, 15 significant digits (+-1 in the last), or 1e-15 absolute for shifted cells
        if any(strcmp(sheet, dec6))
            tol = 0.5e-6 * (1 + 1e-9);
        elseif strcmp(kind, 'derived') || strcmp(kind, 'derived_offset')
            tol = 1e-15; if strcmp(f{11}, 'r9'), tol = 1e-12; end
        elseif target == 0
            tol = 0;
        else
            tol = 10^(floor(log10(abs(target))) - 14) * (1 + 1e-9);
        end
        if strcmp(kind, 'offset') || strcmp(kind, 'derived_offset'), tol = max(tol, 1e-15); end
        good = abs(p - target) <= tol;
        if strcmp(kind, 'block'), n_gen = n_gen + 1; ok_gen = ok_gen + good;
        elseif strcmp(kind, 'derived'), n_der = n_der + 1; ok_der = ok_der + good;
        else, n_shift = n_shift + 1; ok_shift = ok_shift + good; end
    end
end
fclose(fid);
fprintf('%d of %d shifted cells equal the generated (or derived) value plus the listed constant (not counted).\n', ok_shift, n_shift);
fprintf('%d of %d generated cells and %d of %d derived cells reproduced.\n', ok_gen, n_gen, ok_der, n_der);
fprintf('%d of %d claimed cells reproduced in MATLAB/Octave.\n', ok_gen + ok_der, n_gen + n_der);
