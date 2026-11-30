import unittest
from shellgame.takeover import Arena, Input
from shellgame.takeover_entities import Bomb

class CombatPressureTests(unittest.TestCase):
    def test_magnet_pulls_drone_into_contact_and_damages_host(self):
        w=Arena(stage=3);w.board(w.machines['mag']);m=w.machines['mag']
        w.drones=w.drones[:1];d=w.drones[0];d.x,d.y=m.x+100,m.y;d.anchor=d.pos
        before=m.hp
        w.update(.5,Input(aim=(850,390),held=True))
        self.assertLess(m.hp,before)
        self.assertGreater(d.stun,0)
        self.assertEqual(w.stats['hits'],1)

    def test_webbed_drone_contact_still_hurts_core(self):
        w=Arena(stage=3);d=w.drones[0];d.x,d.y=w.pos;d.stun=2
        hp=w.hp;w.update(.01);self.assertEqual(w.hp,hp-1)

    def test_drone_locks_target_before_firing(self):
        w=Arena(stage=3);w.drones=w.drones[:1];d=w.drones[0]
        d.x,d.y=730,390;d.anchor=d.pos;d.cooldown=0
        w.update(.01);self.assertGreater(d.windup,0);self.assertFalse(w.shots)
        locked=d.aim;w.x,w.y=600,550
        w.update(.7);self.assertTrue(w.shots);self.assertEqual(d.aim,locked)
        self.assertGreater(d.cooldown,2)

    def test_stun_interrupts_announced_shot(self):
        w=Arena(stage=3);w.drones=w.drones[:1];d=w.drones[0]
        d.x,d.y=730,390;d.anchor=d.pos;d.cooldown=0
        w.update(.01);d.stun=1;w.update(.7)
        self.assertFalse(w.shots);self.assertEqual(d.windup,0)

    def test_own_blast_hurts_core_and_host(self):
        for host in (None,'mag'):
            w=Arena(stage=3)
            if host:w.board(w.machines[host])
            actor=w.machines[host] if host else w;hp=actor.hp
            w.detonate(Bomb(*w.pos));self.assertEqual(actor.hp,hp-1)

    def test_boss_ground_attack_is_separate_from_environment_arrows(self):
        w=Arena(stage=7);w.boss.cooldown=0;w.update(.01)
        self.assertFalse(any(s.owner in ('guardian','edge_arrow') for s in w.shots))
        self.assertTrue(any(b.team=='enemy' and b.timer>2 for b in w.bombs))

if __name__=='__main__':unittest.main()
