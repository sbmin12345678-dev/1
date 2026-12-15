// ═══════════════════════════════════════════════════════════════
//  펭귄 로봇 3D 프린트 부품 (OpenSCAD)
//
//  부품 하나씩 뽑기:  openscad -D 'part="leg"' -o leg.stl penguin.scad
//  전체 조립 모습 보기: part="assembly" (기본값)
//  모든 부품 한 번에:  ./export_all.sh
//
//  ⚠️ 서보마다 크기가 조금씩 달라요. 출력 전에 캘리퍼스로 재서
//     아래 "서보 치수"를 고치고, 먼저 part="servo_test"(작은 시험 조각)를
//     뽑아서 서보가 쏙 들어가는지 확인하세요.
// ═══════════════════════════════════════════════════════════════

part = "assembly";
// assembly | servo_test | base_plate | leg | foot | body_front | body_back
// shelf | beak_head | beak_jaw | beak_guide | mg90s_mount | flipper | eye

$fn = 64;
TOL = 0.4;          // 끼워 맞춤 여유 (프린터가 빡빡하게 뽑히면 0.5~0.6)

// ───────── 서보 치수 (MG996R: 다리 4개) ─────────
SV_L = 40.7;        // 길이
SV_W = 19.7;        // 폭
SV_H = 36.8;        // 몸통 높이 (바닥 ~ 윗면)
SV_FL_Z = 26.8;     // 바닥 ~ 날개(플랜지) 아랫면
SV_FL_T = 2.5;      // 플랜지 두께
SV_FL_L = 54.0;     // 플랜지 전체 길이
SV_HOLE_DX = 49.0;  // 플랜지 나사 구멍 간격 (길이 방향)
SV_HOLE_DY = 10.0;  // 플랜지 나사 구멍 간격 (폭 방향)
SV_SHAFT_X = 10.2;  // 몸통 끝 ~ 축 중심 거리
SV_SPLINE = 43.0;   // 바닥 ~ 축 끝
HORN_D = 25.0;      // 원형 혼 지름 (MG996R 동봉 원판 혼)
HORN_T = 2.6;       // 혼 두께
HORN_HOLE_R = 8.0;  // 혼 나사 구멍 반지름 위치 (혼마다 다름 → 안 맞으면 드릴로)

// ───────── 서보 치수 (MG90S: 부리 2개 + 날개 2개) ─────────
MS_L = 22.8;
MS_W = 12.2;
MS_H = 22.5;
MS_FL_Z = 15.8;
MS_FL_T = 2.5;
MS_FL_L = 32.2;
MS_HOLE_DX = 27.8;
MS_SHAFT_X = 5.9;
MS_SPLINE = 29.0;

// ───────── 몸통 (달걀 모양) ─────────
EGG_RX = 70;        // 가로 반지름 (가장 넓은 곳)
EGG_RY = 62;        // 앞뒤 반지름
EGG_ZC = 25;        // 가장 넓은 곳의 높이
EGG_RZ_LOW = 55;    // 아래쪽 둥글기
EGG_RZ_UP = 105;    // 위쪽 둥글기 (머리까지 높이 = 25 + 105 = 130mm)
WALL = 2.4;         // 껍데기 두께

// ───────── 다리 배치 ─────────
HIP_X = 38;         // 몸 중심 ~ 고관절 축 (좌우)
HIP_Y = 5;          // 고관절 축 앞뒤 위치
PLATE_T = 5;        // 바닥판 두께

// 다리 내부 치수 (계산값)
LEG_BOX_W = SV_FL_L + 6;          // 다리 박스 폭 (발목 서보가 옆으로 누움)
LEG_BOX_D = SV_FL_Z + 3;          // 다리 박스 깊이 (앞뒤)
LEG_BOX_H = SV_W + 8;             // 다리 박스 높이
LEG_SHAFT_DX = SV_L / 2 - SV_SHAFT_X;   // 박스 중심 ~ 발목 축 (옆으로)
LEG_SHAFT_Z = -LEG_BOX_H / 2;     // 다리 윗면 ~ 발목 축 높이
FOOT_DROP = 26;                    // 발목 축 ~ 발 윗면 (기울여도 안 부딪히게)
FOOT_T = 4;
TAB_Y = LEG_BOX_D / 2 + (SV_SPLINE - SV_FL_Z - SV_FL_T) + HORN_T - 2; // 발 세움판 뒷면

// ═══════════════════════ 공통 도형 ═══════════════════════

module egg(dr = 0) {
    // dr: 안쪽으로 줄이는 양 (껍데기 안쪽면 만들 때)
    union() {
        intersection() {
            translate([0, 0, EGG_ZC])
                scale([EGG_RX - dr, EGG_RY - dr, EGG_RZ_UP - dr]) sphere(1, $fn = 96);
            translate([-500, -500, EGG_ZC]) cube(1000);
        }
        intersection() {
            translate([0, 0, EGG_ZC])
                scale([EGG_RX - dr, EGG_RY - dr, EGG_RZ_LOW - dr]) sphere(1, $fn = 96);
            translate([-500, -500, EGG_ZC - 1000]) cube(1000);
        }
    }
}

// 달걀의 높이 z에서 가로/앞뒤 반지름
function egg_r(z, dr = 0) =
    let(rz = (z >= EGG_ZC ? EGG_RZ_UP : EGG_RZ_LOW) - dr,
        f = sqrt(max(0, 1 - pow((z - EGG_ZC) / rz, 2))))
    [(EGG_RX - dr) * f, (EGG_RY - dr) * f];

// MG996R 모양 (축이 +z, 원점 = 축 중심의 플랜지 윗면 높이)
module mg996r(clear = 0) {
    c = clear;
    translate([-SV_SHAFT_X, -SV_W / 2, -(SV_FL_Z + SV_FL_T)]) {
        translate([-c, -c, 0]) cube([SV_L + 2 * c, SV_W + 2 * c, SV_H]);
        translate([-(SV_FL_L - SV_L) / 2 - c, -c, SV_FL_Z])
            cube([SV_FL_L + 2 * c, SV_W + 2 * c, SV_FL_T]);
    }
    cylinder(d = 6, h = SV_SPLINE - SV_FL_Z - SV_FL_T);
}

// MG996R 플랜지 나사 구멍 (축 기준 위치)
module mg996r_holes(d = 2.8, h = 40) {
    cx = SV_L / 2 - SV_SHAFT_X;
    for (sx = [-1, 1], sy = [-1, 1])
        translate([cx + sx * SV_HOLE_DX / 2, sy * SV_HOLE_DY / 2, -h / 2])
            cylinder(d = d, h = h, $fn = 16);
}

// MG90S 모양 (축이 +z, 원점 = 축 중심의 플랜지 윗면 높이)
module mg90s(clear = 0) {
    c = clear;
    translate([-MS_SHAFT_X, -MS_W / 2, -(MS_FL_Z + MS_FL_T)]) {
        translate([-c, -c, 0]) cube([MS_L + 2 * c, MS_W + 2 * c, MS_H]);
        translate([-(MS_FL_L - MS_L) / 2 - c, -c, MS_FL_Z])
            cube([MS_FL_L + 2 * c, MS_W + 2 * c, MS_FL_T]);
    }
    cylinder(d = 5, h = MS_SPLINE - MS_FL_Z - MS_FL_T);
}

module mg90s_holes(d = 2.0, h = 40) {
    cx = MS_L / 2 - MS_SHAFT_X;
    for (sx = [-1, 1])
        translate([cx + sx * MS_HOLE_DX / 2, 0, -h / 2]) cylinder(d = d, h = h, $fn = 16);
}

// 원형 혼이 들어갈 홈 + 나사 구멍 + 가운데 드라이버 구멍 (면 = z=0, 홈은 -z 방향)
module horn_seat(depth = 2) {
    translate([0, 0, -depth]) cylinder(d = HORN_D + TOL * 2, h = depth + 1);
    translate([0, 0, -50]) cylinder(d = 7, h = 60);               // 가운데 나사 드라이버 구멍
    for (a = [0 : 90 : 270])
        rotate(a) translate([HORN_HOLE_R, 0, -20]) cylinder(d = 1.8, h = 25, $fn = 12);
}

// ═══════════════════════ 부품 ═══════════════════════

// 서보가 잘 끼워지는지 보는 시험 조각 (5분 출력)
module servo_test() {
    difference() {
        translate([-SV_SHAFT_X - (SV_FL_L - SV_L) / 2 - 4, -SV_W / 2 - 4, -4])
            cube([SV_FL_L + 8, SV_W + 8, 4]);
        mg996r(TOL);
        translate([0, 0, -50]) linear_extrude(100) projection() mg996r(TOL);
        mg996r_holes();
    }
}

// 바닥판: 고관절 서보 2개를 거꾸로(축이 아래로) 끼움
LUG_ANGLES = [50, 90, 130, 230, 270, 310];
function lug_pos(a) = let(r = egg_r(0, WALL)) [(r[0] - 6) * cos(a), (r[1] - 6) * sin(a)];
POST_POS = [[20, 42], [-20, 42], [20, -42], [-20, -42]];

module base_plate() {
    r = egg_r(0);
    difference() {
        translate([0, 0, -PLATE_T]) scale([r[0], r[1], 1]) cylinder(r = 1, h = PLATE_T, $fn = 96);
        for (s = [-1, 1]) translate([s * HIP_X, HIP_Y, 0]) rotate([0, 0, -90]) {
            // 서보 몸통 구멍 (축 쪽이 바닥판을 통과해서 아래로)
            translate([0, 0, -20]) linear_extrude(40)
                translate([-SV_SHAFT_X - TOL, -SV_W / 2 - TOL]) square([SV_L + 2 * TOL, SV_W + 2 * TOL]);
            mg996r_holes();
        }
        for (a = LUG_ANGLES) translate([each lug_pos(a), -10]) cylinder(d = 3.4, h = 20, $fn = 16);
        for (p = POST_POS) translate([each p, -10]) cylinder(d = 3.4, h = 20, $fn = 16);
        // 배선 구멍
        translate([0, -15, -10]) scale([1, 0.6, 1]) cylinder(d = 26, h = 20);
        // 무게 줄이기 구멍
        translate([0, 28, -10]) cylinder(d = 18, h = 20);
    }
}

// 다리: 위 = 고관절 혼 홈, 앞 = 발목 서보 주머니 (서보가 옆으로 누움)
// 왼쪽/오른쪽 똑같은 부품 2개 출력. 발목 서보는 축이 '바깥쪽'에 오게 끼움.
module leg() {
    W = LEG_BOX_W; D = LEG_BOX_D; H = LEG_BOX_H;
    difference() {
        translate([-W / 2, -D / 2, -H]) rounded_box([W, D, H], 3);
        // 위: 고관절 혼
        horn_seat(2);
        // 앞: 발목 서보 (축 방향 +y, 축이 +x쪽)
        translate([LEG_SHAFT_DX, D / 2, LEG_SHAFT_Z]) rotate([-90, 0, 0]) rotate([0, 0, 180]) {
            mg996r(TOL);
            translate([0, 0, 0]) mg996r_holes(d = 2.8, h = 30);
        }
        // 서보 선 빠지는 홈
        for (sx = [-1, 1]) translate([sx * (W / 2 - 3), 0, LEG_SHAFT_Z]) cube([8, D + 2, 6], center = true);
    }
}

module rounded_box(s, r) {
    hull() for (x = [r, s[0] - r], y = [r, s[1] - r])
        translate([x, y, 0]) cylinder(r = r, h = s[2], $fn = 24);
}

// 발: 넓적한 펭귄 발 + 발목 혼에 붙는 세움판
module foot() {
    tab_w = HORN_D + 8;
    tab_h = FOOT_DROP + HORN_D / 2 + 4;
    difference() {
        union() {
            // 발판 (발가락 세 개)
            translate([0, 0, -FOOT_DROP - FOOT_T]) linear_extrude(FOOT_T) foot_shape();
            // 세움판
            translate([-tab_w / 2, TAB_Y, -FOOT_DROP - FOOT_T]) cube([tab_w, 4, tab_h + FOOT_T]);
            // 보강대
            for (sx = [-1, 1]) translate([sx * (tab_w / 2 - 3) - 1.5, TAB_Y + 4, -FOOT_DROP])
                rotate([90, 0, 90]) linear_extrude(3) polygon([[0, 0], [14, 0], [0, 14]]);
            for (sx = [-1, 1]) translate([sx * (tab_w / 2 - 3) - 1.5, TAB_Y, -FOOT_DROP])
                mirror([0, 1, 0]) rotate([90, 0, 90]) linear_extrude(3) polygon([[0, 0], [10, 0], [0, 10]]);
        }
        // 혼 홈 (세움판 뒷면)
        translate([0, TAB_Y, 0]) rotate([90, 0, 0]) mirror([0, 0, 1]) horn_seat(2);
    }
}

module foot_shape() {
    // 발목 축 기준. 뒤꿈치는 다리 밑, 발가락은 앞으로
    hull() {
        translate([0, -LEG_BOX_D / 2 - 4]) scale([1, 0.6]) circle(r = 20);
        translate([0, TAB_Y + 10]) square([46, 2], center = true);
    }
    for (a = [-28, 0, 28]) translate([0, TAB_Y + 10]) rotate(a)
        hull() { circle(r = 8); translate([0, 26]) circle(r = 7); }
}

// 몸통 껍데기 (앞/뒤 반쪽)
SPLIT_BOLTS = [[52, 70], [-52, 70], [0, 118]];   // 앞뒤를 잇는 볼트 (x, z)
FLIPPER_Z = 85;
FLIPPER_Y = -8;
BEAK_Z = 92;
EYE_Z = 108;
EYE_X = 21;

module shell_half(front = true) {
    sgn = front ? 1 : -1;
    difference() {
        intersection() {
            egg();
            union() {
                difference() { egg(); egg(WALL); }
                // 바닥 고정 귀
                for (a = LUG_ANGLES) if ((sin(a) > 0) == front)
                    translate([each lug_pos(a), 0]) cylinder(d = 14, h = 5);
                // 앞뒤 잇는 볼트 블록
                for (b = SPLIT_BOLTS) translate([b[0], sgn * 5, b[1]]) cube([12, 10, 12], center = true);
            }
            // 반쪽만
            translate([-200, front ? 0 : -400, -1]) cube([400, 400, 400]);
        }
        for (a = LUG_ANGLES) translate([each lug_pos(a), -1]) cylinder(d = 3.2, h = 20, $fn = 16);
        for (b = SPLIT_BOLTS) translate([b[0], 0, b[1]]) rotate([90, 0, 0])
            cylinder(d = 3.4, h = 40, center = true, $fn = 16);
        if (front) {
            // 부리 구멍
            translate([0, 40, BEAK_Z]) cube([18, 40, 14], center = true);
            // 눈 구멍
            for (s = [-1, 1]) translate([s * EYE_X, 0, EYE_Z]) rotate([-90, 0, 0])
                cylinder(d = 20 + TOL, h = 100);
            // 스피커 구멍 (배)
            for (i = [-3 : 3], j = [-2 : 2]) if (i * i + j * j * 2.2 < 11)
                translate([i * 6, 0, 45 + j * 6]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 100, $fn = 12);
        } else {
            // 날개 서보 구멍 (양옆)
            for (s = [-1, 1]) translate([s * 50, FLIPPER_Y, FLIPPER_Z]) rotate([0, s * 90, 0])
                cylinder(d = 13, h = 40);
            // 전원 스위치 (등)
            translate([0, -60, 30]) cube([13.5, 30, 19.5], center = true);
            // 마이크 구멍 (정수리 뒤)
            translate([0, -12, 120]) rotate([-20, 0, 0]) cylinder(d = 7, h = 30);
            // 충전/USB 선 구멍
            translate([0, -60, 12]) rotate([90, 0, 0]) cylinder(d = 10, h = 20, center = true);
        }
    }
}

// 전자부품 선반: 라즈베리파이를 올리고, 기둥 4개로 바닥판에 고정
SHELF_Z = 55;
module shelf() {
    r = egg_r(SHELF_Z, WALL);
    difference() {
        union() {
            translate([0, 0, SHELF_Z - 3]) scale([r[0] - 3, r[1] - 3, 1]) cylinder(r = 1, h = 3, $fn = 96);
            for (p = POST_POS) translate([each p, 0]) cylinder(d = 9, h = SHELF_Z - 3);
        }
        for (p = POST_POS) translate([each p, -1]) cylinder(d = 2.8, h = 12, $fn = 16);
        // 라즈베리파이 나사 구멍 (간격 58 x 49) → M2.5 육각 스페이서(5mm)로 띄워서 고정
        for (x = [-29, 29], y = [-24.5, 24.5]) translate([x - 3.5, y, SHELF_Z - 5]) cylinder(d = 2.8, h = 15, $fn = 16);
        // 배선 구멍
        for (s = [-1, 1]) translate([s * 48, 0, 0]) scale([0.5, 1, 1]) cylinder(d = 34, h = 100);
        translate([0, 44, 0]) scale([1.4, 0.5, 1]) cylinder(d = 30, h = 100);
    }
}

// 부리 머리: 윗부리 + 아래부리용 MG90S 집 + 뒤로 뻗은 미끄럼 막대
BEAK_TONGUE = [13, 9, 55];
module beak_head() {
    difference() {
        union() {
            // 서보 집
            translate([-15, -14, -10]) rounded_box([30, 24, 20], 4);
            // 윗부리 (앞으로 뾰족)
            hull() {
                translate([-15, 6, 0]) cube([30, 4, 10]);
                translate([0, 34, 1]) scale([1, 1, 0.5]) sphere(r = 4);
            }
            // 미끄럼 막대 (몸 안으로 들어감)
            translate([-BEAK_TONGUE[0] / 2, -14 - BEAK_TONGUE[2], -BEAK_TONGUE[1] / 2]) cube([BEAK_TONGUE[0], BEAK_TONGUE[2] + 1, BEAK_TONGUE[1]]);
        }
        // MG90S: 축이 +x(오른쪽 옆), 축은 앞쪽 아래
        translate([15 - 3, 2, -3]) rotate([0, 90, 0]) rotate([0, 0, 90]) {
            mg90s(TOL);
            translate([0, 0, -30]) linear_extrude(30) projection() mg90s(TOL);
        }
        // 링크 철사 구멍
        translate([0, -14 - BEAK_TONGUE[2] + 4, -20]) cylinder(d = 1.8, h = 40, $fn = 12);
        // 서보 선 홈 (막대 위)
        translate([-3, -14 - BEAK_TONGUE[2] - 1, BEAK_TONGUE[1] / 2 - 2]) cube([6, BEAK_TONGUE[2] + 20, 4]);
    }
}

// 아래부리: MG90S 혼(한쪽 팔 혼)에 옆판을 나사로 고정
module beak_jaw() {
    difference() {
        union() {
            hull() {
                translate([-14, -6, -12]) cube([28, 6, 3]);
                translate([0, 28, -10]) scale([1, 1, 0.4]) sphere(r = 3);
            }
            translate([13, -10, -12]) cube([3, 20, 12]);
        }
        // 혼 축 구멍 + 혼 나사 구멍
        translate([10, 2, -3]) rotate([0, 90, 0]) cylinder(d = 7, h = 10);
        for (d = [6, 10]) translate([10, 2 - d, -3]) rotate([0, 90, 0]) cylinder(d = 1.6, h = 10, $fn = 12);
    }
}

// 부리 가이드: 몸 안쪽 부리 구멍 뒤에 붙임 (미끄럼 막대가 지나감)
module beak_guide() {
    difference() {
        translate([-12, 0, -10]) cube([24, 25, 20]);
        translate([-(BEAK_TONGUE[0] + 2 * TOL) / 2, -1, -(BEAK_TONGUE[1] + 2 * TOL) / 2])
            cube([BEAK_TONGUE[0] + 2 * TOL, 30, BEAK_TONGUE[1] + 2 * TOL]);
        translate([-3, -1, BEAK_TONGUE[1] / 2 - 1]) cube([6, 30, 4]);   // 선 지나가는 홈
    }
}

// MG90S 받침 (날개 2개 + 부리 밀기 1개 = 3개 출력). 몸 안쪽에 글루건으로 붙임
module mg90s_mount() {
    difference() {
        union() {
            translate([-MS_SHAFT_X - 8, -MS_W / 2 - 4, -3]) cube([MS_FL_L + 6, MS_W + 8, 3]);
            for (sy = [-1, 1]) translate([-MS_SHAFT_X - 8, sy > 0 ? MS_W / 2 + 1 : -MS_W / 2 - 4, -3 - 12])
                cube([MS_FL_L + 6, 3, 15]);
        }
        translate([0, 0, -50]) linear_extrude(100) projection() mg90s(TOL);
        mg90s_holes();
    }
}

// 날개: 안쪽 기둥(허브)이 몸에서 띄워줘서 아래로 내려도 배에 안 닿음
FLIP_HUB = 13;
module flipper() {
    difference() {
        union() {
            cylinder(d = 17, h = FLIP_HUB);
            translate([0, 0, FLIP_HUB - 4]) linear_extrude(4) hull() {
                circle(r = 11);
                translate([4, -62]) scale([0.6, 1]) circle(r = 12);
            }
        }
        // 혼 (MG90S 한쪽 팔 혼) 홈 — 몸 쪽 면(z=0)
        translate([0, 0, -1]) hull() { cylinder(d = 7.5, h = 3.5); translate([0, -16, 0]) cylinder(d = 4.5, h = 3.5); }
        translate([0, 0, -1]) cylinder(d = 3, h = 30, $fn = 16);
        translate([0, 0, 4]) cylinder(d = 6.5, h = 30, $fn = 24);   // 혼 나사 드라이버 구멍
        for (d = [8, 12]) translate([0, -d, -1]) cylinder(d = 1.6, h = 30, $fn = 12);
    }
}

// 눈 (구멍에 끼우는 동그란 렌즈. 흰색/투명으로 출력하고 뒤에 LED를 붙여도 됨)
module eye() {
    cylinder(d = 20, h = 3);
    translate([0, 0, 3]) cylinder(d = 24, h = 1.2);
}

// ═══════════════════════ 조립 모습 ═══════════════════════
GROUND = -(SV_SPLINE - SV_FL_Z - SV_FL_T) - HORN_T + 2 - FOOT_DROP - FOOT_T - LEG_BOX_H;

module leg_assembly(s) {
    // s = -1 왼쪽, 1 오른쪽
    translate([s * HIP_X, HIP_Y, -(SV_SPLINE - SV_FL_Z - SV_FL_T) - HORN_T + 2]) {
        mirror([s > 0 ? 0 : 1, 0, 0]) {
            color("SteelBlue") leg();
            translate([LEG_SHAFT_DX, 0, LEG_SHAFT_Z]) color("Orange") foot();
            %translate([LEG_SHAFT_DX, LEG_BOX_D / 2, LEG_SHAFT_Z])
                rotate([-90, 0, 0]) rotate([0, 0, 180]) mg996r();
        }
    }
}

module assembly() {
    color("SlateGray") base_plate();
    for (s = [-1, 1]) {
        translate([s * HIP_X, HIP_Y, 0]) rotate([0, 0, -90]) %rotate([180, 0, 0]) mg996r();
        leg_assembly(s);
    }
    color("DimGray") shelf();
    color("WhiteSmoke", 0.9) shell_half(true);
    color("#223344", 0.9) shell_half(false);
    egg_front_y = egg_r(BEAK_Z)[1];
    color("Orange") translate([0, egg_front_y + 15, BEAK_Z]) { beak_head(); beak_jaw(); }
    color("Gray") translate([0, egg_front_y - WALL - 25 - 1, BEAK_Z]) beak_guide();
    for (s = [-1, 1]) color("#223344") mirror([s > 0 ? 0 : 1, 0, 0])
        translate([egg_r(FLIPPER_Z)[0] * sqrt(1 - pow(FLIPPER_Y / egg_r(FLIPPER_Z)[1], 2)) + 3, FLIPPER_Y, FLIPPER_Z])
            rotate([0, 90, 0]) rotate([0, 0, 90]) flipper();
    for (s = [-1, 1]) color("Cyan") translate([s * EYE_X, egg_r(EYE_Z)[1] * sqrt(1 - pow(EYE_X / egg_r(EYE_Z)[0], 2)) - 3.5, EYE_Z])
        rotate([-90, 0, 0]) eye();
}

// ═══════════════════════ 출력 방향으로 배치 ═══════════════════════
if (part == "assembly") assembly();
else if (part == "servo_test") translate([0, 0, 4]) servo_test();
else if (part == "base_plate") translate([0, 0, PLATE_T]) base_plate();
else if (part == "leg") rotate([90, 0, 0]) translate([0, LEG_BOX_D / 2, 0]) leg();     // 등을 바닥에
else if (part == "foot") translate([0, 0, FOOT_DROP + FOOT_T]) foot();
else if (part == "body_front") rotate([90, 0, 0]) shell_half(true);                      // 자른 면을 바닥에
else if (part == "body_back") rotate([-90, 0, 0]) shell_half(false);
else if (part == "shelf") rotate([180, 0, 0]) translate([0, 0, -SHELF_Z]) shelf();       // 뒤집어서
else if (part == "beak_head") translate([0, 0, 15]) rotate([0, -90, 0]) beak_head();     // 옆으로 눕혀서
else if (part == "beak_jaw") rotate([0, 90, 0]) translate([-16, 0, 0]) beak_jaw();      // 옆판을 바닥에
else if (part == "beak_guide") rotate([90, 0, 0]) beak_guide();
else if (part == "mg90s_mount") rotate([180, 0, 0]) mg90s_mount();
else if (part == "flipper") translate([0, 0, FLIP_HUB]) rotate([180, 0, 0]) flipper();   // 날개판을 바닥에
else if (part == "eye") eye();
