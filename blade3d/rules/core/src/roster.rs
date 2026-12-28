//! Who plays. All of them are made up. Each quality goes from 0 to 6, as in the classic, and spread about as widely as there:
//! most are 2 to 4, a 5 is one of the best at it, a 6 is rare. What each of them does on the ice is in `card`.
use crate::game::Card;
pub struct Player { pub name: &'static str, pub from: &'static str, pub cm: u8, pub kg: u8, pub right: bool, pub age: u8, pub is: [u8; 12] }
/// skaters: what the twelve numbers are
pub const SKATER: [&str; 12] = ["AGILITY", "SPEED", "OFFENCE", "DEFENCE", "SHOT POWER", "CHECKING", "STICKHANDLING", "SHOT ACCURACY", "STAMINA", "ROUGHNESS", "PASSING", "AGGRESSION"];
/// goalkeepers: the glove is the left hand
pub const KEEPER: [&str; 12] = ["AGILITY", "SPEED", "READS THE PLAY", "REFLEXES", "PUCK CONTROL", "", "", "GLOVE HIGH", "BLOCKER HIGH", "GLOVE SIDE LOW", "STICK SIDE LOW", ""];
const fn p(name: &'static str, from: &'static str, cm: u8, kg: u8, right: bool, age: u8, is: [u8; 12]) -> Player { Player { name, from, cm, kg, right, age, is } }
/// team, line, place: goalkeeper, left and right defender, left wing, centre, right wing
pub const TEAMS: [[[Player; 6]; 2]; 2] = [
    [[p("EERO VALTAKARI", "FINLAND", 185, 84, false, 29, [4, 4, 4, 4, 3, 0, 0, 5, 4, 4, 3, 0]), p("BRAM OSTERLING", "CANADA", 190, 99, false, 31, [2, 3, 2, 5, 4, 4, 2, 2, 5, 3, 3, 3]), p("DUNCAN MACASKREE", "CANADA", 188, 97, true, 27, [3, 3, 3, 4, 5, 3, 2, 2, 4, 4, 2, 4]),
      p("PETR HLAVINKA", "CZECHIA", 180, 86, false, 24, [4, 5, 5, 2, 3, 2, 4, 4, 4, 1, 3, 2]), p("TOBY KETTERIDGE", "CANADA", 185, 92, false, 26, [4, 5, 5, 4, 4, 3, 5, 4, 5, 2, 5, 3]), p("RUNE SOLVANG", "NORWAY", 183, 88, true, 25, [4, 4, 4, 3, 5, 3, 4, 5, 3, 2, 3, 3])],
     [p("EERO VALTAKARI", "FINLAND", 185, 84, false, 29, [4, 4, 4, 4, 3, 0, 0, 5, 4, 4, 3, 0]), p("MIKKO HARJULEHTO", "FINLAND", 186, 94, false, 22, [3, 3, 2, 3, 2, 3, 3, 1, 3, 2, 4, 2]), p("WALT PRZYBECK", "USA", 193, 104, true, 33, [1, 2, 1, 4, 4, 5, 1, 1, 3, 5, 2, 5]),
      p("LUKAS STEINHAGEN", "GERMANY", 184, 90, false, 28, [3, 3, 3, 3, 3, 3, 3, 2, 4, 3, 3, 3]), p("ANTON BJURVALL", "SWEDEN", 178, 81, false, 23, [5, 4, 3, 3, 2, 1, 4, 3, 4, 0, 4, 1]), p("CALLUM THRESHER", "CANADA", 187, 95, true, 30, [3, 3, 3, 3, 3, 4, 2, 2, 3, 5, 2, 5])]],
    [[p("OTTO LINDEGAARD", "DENMARK", 188, 88, false, 32, [3, 3, 3, 3, 3, 0, 0, 3, 3, 2, 4, 0]), p("GRIGORI ZAVELYEV", "RUSSIA", 187, 98, false, 28, [3, 3, 3, 4, 3, 3, 3, 2, 4, 2, 4, 2]), p("HANK DOBBINS", "USA", 191, 101, true, 30, [2, 2, 1, 4, 4, 5, 1, 1, 4, 5, 2, 4]),
      p("MAREK STRAKOVEC", "SLOVAKIA", 182, 87, false, 26, [3, 4, 4, 2, 4, 2, 3, 4, 3, 3, 3, 3]), p("REMI DESROCHEAU", "CANADA", 180, 85, false, 24, [5, 4, 4, 3, 3, 1, 5, 4, 3, 1, 4, 1]), p("JESPER KVARNLOF", "SWEDEN", 185, 89, true, 27, [3, 4, 4, 3, 4, 3, 3, 3, 4, 2, 2, 2])],
     [p("OTTO LINDEGAARD", "DENMARK", 188, 88, false, 32, [3, 3, 3, 3, 3, 0, 0, 3, 3, 2, 4, 0]), p("IVARS KALNPETERS", "LATVIA", 189, 96, false, 25, [2, 3, 2, 3, 3, 3, 2, 2, 3, 3, 2, 3]), p("COLE RADFORTH", "USA", 186, 95, true, 21, [3, 3, 2, 2, 5, 3, 2, 1, 2, 3, 2, 3]),
      p("DMITRI OSKOLNY", "RUSSIA", 177, 80, true, 22, [5, 5, 3, 1, 2, 1, 4, 3, 2, 1, 3, 1]), p("NED HOLLOWBROOK", "USA", 188, 93, false, 29, [3, 3, 3, 4, 3, 4, 3, 2, 5, 4, 3, 4]), p("SANDRO BRUNNGASS", "SWITZERLAND", 181, 84, true, 23, [3, 3, 2, 3, 2, 2, 3, 2, 3, 2, 3, 2])]]];
pub fn player(team: u8, place: u8, line: u8) -> &'static Player { &TEAMS[team as usize % 2][line as usize % 2][place as usize % 6] }
impl Player {
    pub fn card(&self, keeper: bool) -> Card {
        let q = self.is.map(|v| v as f32);
        if keeper { return Card { speed: 0.22 + 0.06 * q[1], agile: 0.42 + 0.06 * q[0], aim: 0.6, hands: 0.7, weight: 420.0, sides: [q[7], q[8], q[9], q[10]].map(|v| 0.07 * (v - 3.0)), ..Card::PLAIN }; }
        Card { speed: 0.42 + 0.06 * q[1], agile: 0.42 + 0.06 * q[0], aim: 0.42 + 0.07 * q[7], hands: 0.42 + 0.065 * q[6], weight: self.kg as f32, power: 0.91 + 0.03 * q[4], check: 0.85 + 0.05 * q[5], stay: q[8] / 6.0, pass: q[10] / 6.0, off: 0.64 + 0.12 * q[2], def: 0.64 + 0.12 * q[3], rough: 0.46 + 0.18 * q[9], aggr: 0.52 + 0.16 * q[11], right: self.right, sides: [0.0; 4] }
    }
    /// how sure a goalkeeper is altogether
    pub fn good(&self) -> f32 { let q = &self.is; 0.12 + 0.03 * (q[0] + q[2] + 2 * q[3]) as f32 }
    /// one number for all of it, 40 to 99
    pub fn all(&self, place: u8) -> u8 {
        let w: [f32; 12] = match place { 0 => [2.0, 1.0, 3.0, 4.0, 1.0, 0.0, 0.0, 2.0, 2.0, 2.0, 2.0, 0.0], 1 | 2 => [2.0, 2.0, 1.0, 4.0, 2.0, 2.0, 1.0, 1.0, 2.0, 0.0, 2.0, 0.0], _ => [2.0, 3.0, 4.0, 1.0, 2.0, 1.0, 3.0, 3.0, 2.0, 0.0, 2.0, 0.0] };
        let (mut a, mut b) = (0.0, 0.0); for i in 0..12 { a += w[i] * self.is[i] as f32; b += w[i]; } (40.0 + 59.0 * a / b / 5.0).min(99.0) as u8
    }
}
