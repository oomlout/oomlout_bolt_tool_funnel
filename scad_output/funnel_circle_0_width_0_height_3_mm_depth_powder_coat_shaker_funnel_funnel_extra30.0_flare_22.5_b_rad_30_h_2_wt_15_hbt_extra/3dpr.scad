$fn = 50;


difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						cylinder(h = 30, r1 = 52.5000000000, r2 = 22.5000000000);
					}
					union() {
						cylinder(h = 30, r1 = 50.5000000000, r2 = 20.5000000000);
					}
				}
			}
		}
		translate(v = [0, 0, 30]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						cylinder(h = 15, r = 22.5000000000);
					}
					union() {
						cylinder(h = 15, r = 20.5000000000);
					}
				}
			}
		}
	}
	union();
}