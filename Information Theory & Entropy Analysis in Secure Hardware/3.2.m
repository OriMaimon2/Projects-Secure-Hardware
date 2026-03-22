clear
L = 100000; 
h = zeros(1,16);
mi = zeros(1,16);

for a=0:1
    for b=0:1
        for c=0:1
            for d=0:1         
                s = [a, b, c, d];
                k = s(4)+2*s(3)+4*s(2)+8*s(1);
                M = RNG1(s, L);
                A = zeros(1, 16); % Histogram array

                for i=1:1:L
                    m = M(i, :);
                    % Convert from 4-bits to int:
                    value = m(4)+2*m(3)+4*m(2)+8*m(1);
                     % Add to the histogram array:
                    A(1, value + 1) = A(1, value + 1) + 1;
                end

                % The probability array:
                B = A./L;

                % Calc the entropy:
                H = 0;
                for i=1:1:16
                    if B(i)~=0
                        H = H - B(i)*log2(B(i));
                    end
                end
                h(1, k + 1) = H;

                % Calc the MI--------------------------------------------------------------

                C = zeros(16,16);
                for i=1:1:L-1
                    m1 = M(i, :);
                    m2 = M(i+1, :);
                    % Convert from 4-bits to int:
                    value1 = m1(4)+2*m1(3)+4*m1(2)+8*m1(1);
                    value2 = m2(4)+2*m2(3)+4*m2(2)+8*m2(1);
                    % Add to the histogram array:
                    C(value1 + 1, value2 + 1) = C(value1 + 1, value2 + 1) + 1;
                end

                D = C./(L-1);

                MI = 0;
                for i=1:1:16
                    for j=1:1:16
                        if D(i,j)==0
                        else
                            MI = MI + D(i, j)*log2(D(i,j)/(B(i)*B(j)));
                        end
                    end
                end
                mi(1, k + 1) = MI;
            end
        end
    end
end

Entropy = mean(h);
Mutal_Info = mean(mi);
score1 = (Entropy - Mutal_Info)/4

h = zeros(1,16);
mi = zeros(1,16);

for a=0:1
    for b=0:1
        for c=0:1
            for d=0:1         
                s = [a, b, c, d];
                k = s(4)+2*s(3)+4*s(2)+8*s(1);
                M = RNG2(s, L);
                A = zeros(1, 16); % Histogram array

                for i=1:1:L
                    m = M(i, :);
                    % Convert from 4-bits to int:
                    value = m(4)+2*m(3)+4*m(2)+8*m(1);
                     % Add to the histogram array:
                    A(1, value + 1) = A(1, value + 1) + 1;
                end

                % The probability array:
                B = A./L;

                % Calc the entropy:
                H = 0;
                for i=1:1:16
                    if B(i)~=0
                        H = H - B(i)*log2(B(i));
                    end
                end
                h(1, k + 1) = H;

                % Calc the MI--------------------------------------------------------------

                C = zeros(16,16);
                for i=1:1:L-1
                    m1 = M(i, :);
                    m2 = M(i+1, :);
                    % Convert from 4-bits to int:
                    value1 = m1(4)+2*m1(3)+4*m1(2)+8*m1(1);
                    value2 = m2(4)+2*m2(3)+4*m2(2)+8*m2(1);
                    % Add to the histogram array:
                    C(value1 + 1, value2 + 1) = C(value1 + 1, value2 + 1) + 1;
                end

                D = C./(L-1);

                MI = 0;
                for i=1:1:16
                    for j=1:1:16
                        if D(i,j)==0
                        else
                            MI = MI + D(i, j)*log2(D(i,j)/(B(i)*B(j)));
                        end
                    end
                end
                mi(1, k + 1) = MI;
            end
        end
    end
end

Entropy = mean(h);
Mutal_Info = mean(mi);
score2 = (Entropy - Mutal_Info)/4


h = zeros(1,16);
mi = zeros(1,16);

for a=0:1
    for b=0:1
        for c=0:1
            for d=0:1         
                s = [a, b, c, d];
                k = s(4)+2*s(3)+4*s(2)+8*s(1);
                M = RNG3(s, L);
                A = zeros(1, 16); % Histogram array

                for i=1:1:L
                    m = M(i, :);
                    % Convert from 4-bits to int:
                    value = m(4)+2*m(3)+4*m(2)+8*m(1);
                     % Add to the histogram array:
                    A(1, value + 1) = A(1, value + 1) + 1;
                end

                % The probability array:
                B = A./L;

                % Calc the entropy:
                H = 0;
                for i=1:1:16
                    if B(i)~=0
                        H = H - B(i)*log2(B(i));
                    end
                end
                h(1, k + 1) = H;

                % Calc the MI--------------------------------------------------------------

                C = zeros(16,16);
                for i=1:1:L-1
                    m1 = M(i, :);
                    m2 = M(i+1, :);
                    % Convert from 4-bits to int:
                    value1 = m1(4)+2*m1(3)+4*m1(2)+8*m1(1);
                    value2 = m2(4)+2*m2(3)+4*m2(2)+8*m2(1);
                    % Add to the histogram array:
                    C(value1 + 1, value2 + 1) = C(value1 + 1, value2 + 1) + 1;
                end

                D = C./(L-1);

                MI = 0;
                for i=1:1:16
                    for j=1:1:16
                        if D(i,j)==0
                        else
                            MI = MI + D(i, j)*log2(D(i,j)/(B(i)*B(j)));
                        end
                    end
                end
                mi(1, k + 1) = MI;
            end
        end
    end
end

Entropy = mean(h);
Mutal_Info = mean(mi);
score3 = (Entropy - Mutal_Info)/4

h = zeros(1,16);
mi = zeros(1,16);

for a=0:1
    for b=0:1
        for c=0:1
            for d=0:1         
                s = [a, b, c, d];
                k = s(4)+2*s(3)+4*s(2)+8*s(1);
                M = RNG4(s, L);
                A = zeros(1, 16); % Histogram array

                for i=1:1:L
                    m = M(i, :);
                    % Convert from 4-bits to int:
                    value = m(4)+2*m(3)+4*m(2)+8*m(1);
                     % Add to the histogram array:
                    A(1, value + 1) = A(1, value + 1) + 1;
                end

                % The probability array:
                B = A./L;

                % Calc the entropy:
                H = 0;
                for i=1:1:16
                    if B(i)~=0
                        H = H - B(i)*log2(B(i));
                    end
                end
                h(1, k + 1) = H;

                % Calc the MI--------------------------------------------------------------

                C = zeros(16,16);
                for i=1:1:L-1
                    m1 = M(i, :);
                    m2 = M(i+1, :);
                    % Convert from 4-bits to int:
                    value1 = m1(4)+2*m1(3)+4*m1(2)+8*m1(1);
                    value2 = m2(4)+2*m2(3)+4*m2(2)+8*m2(1);
                    % Add to the histogram array:
                    C(value1 + 1, value2 + 1) = C(value1 + 1, value2 + 1) + 1;
                end

                D = C./(L-1);

                MI = 0;
                for i=1:1:16
                    for j=1:1:16
                        if D(i,j)==0
                        else
                            MI = MI + D(i, j)*log2(D(i,j)/(B(i)*B(j)));
                        end
                    end
                end
                mi(1, k + 1) = MI;
            end
        end
    end
end

Entropy = mean(h);
Mutal_Info = mean(mi);
score4 = (Entropy - Mutal_Info)/4