//! From blocks that jump to each other to loops and labelled blocks: Rust knows no goto.
use crate::*;
pub struct Shape { pub order: Vec<usize>, pub number: Vec<usize>, pub children: Vec<Vec<usize>>, pub merge: Vec<bool>, pub header: Vec<bool>, pub tangled: bool }
pub fn next(f: &Func, b: usize) -> Vec<usize> {
    let mut v: Vec<usize> = match &f.blocks[b].end { End::Jump(a) => vec![f.index[a]], End::Cond(a, b) => vec![f.index[b], f.index[a]], End::Table(t) => t.iter().map(|a| f.index[a]).collect(), End::Leave => vec![] };
    let mut s = HashSet::new(); v.retain(|x| s.insert(*x)); v
}
pub fn shape(f: &Func) -> Shape {
    let n = f.blocks.len(); let succ: Vec<Vec<usize>> = (0..n).map(|b| next(f, b)).collect();
    let mut seen = vec![false; n]; let mut post = vec![]; let mut stack = vec![(0usize, 0usize)]; seen[0] = true;
    while let Some((b, k)) = stack.pop() { if k < succ[b].len() { stack.push((b, k + 1)); let s = succ[b][k]; if !seen[s] { seen[s] = true; stack.push((s, 0)) } } else { post.push(b) } }
    let order: Vec<usize> = post.into_iter().rev().collect();
    let mut number = vec![usize::MAX; n]; for (i, &b) in order.iter().enumerate() { number[b] = i }
    let mut pred = vec![vec![]; n]; for &b in &order { for &s in &succ[b] { pred[s].push(b) } }
    let mut dom = vec![usize::MAX; n]; dom[0] = 0; let mut change = true;
    while change { change = false; for &b in &order[1..] {
        let mut d = usize::MAX;
        for &p in &pred[b] { if dom[p] == usize::MAX { continue } if d == usize::MAX { d = p } else { let (mut a, mut e) = (p, d); while a != e { while number[a] > number[e] { a = dom[a] } while number[e] > number[a] { e = dom[e] } } d = a } }
        if dom[b] != d { dom[b] = d; change = true }
    } }
    let mut children = vec![vec![]; n]; for &b in &order[1..] { children[dom[b]].push(b) }
    let mut merge = vec![false; n]; let mut header = vec![false; n]; let mut tangled = false;
    for &b in &order {
        let mut forward = 0;
        for &p in &pred[b] { if number[p] >= number[b] { header[b] = true; let mut a = p; while a != b && a != 0 { a = dom[a] } if a != b { tangled = true } } else { forward += 1 } }
        merge[b] = forward > 1;
    }
    Shape { order, number, children, merge, header, tangled }
}
