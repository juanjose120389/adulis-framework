import unittest

from control.communication_aware_adulis_controller import (
    CommunicationAwareADULISController,
)
from model.constant_speed_profile import ConstantSpeedProfile
from model.streetlight import StreetLight
from model.user import User
from network.message import NeighborMessage
from network.simulated_network import SimulatedNetwork


class SimulatedNetworkTests(unittest.TestCase):
    def test_latency_and_delivery_are_recorded(self):
        network = SimulatedNetwork(latency_seconds=2.0, random_seed=7)
        message = NeighborMessage(
            message_id=1,
            source_id=1,
            destination_id=2,
            user_id=1,
            user_position=10.0,
            user_speed=1.4,
            user_direction=1,
            hop=1,
            created_at=1.0,
            deliver_at=3.0,
            expires_at=10.0,
        )
        self.assertTrue(network.send(message))
        self.assertEqual(network.deliver(2.9), [])
        self.assertEqual(network.deliver(3.0), [message])
        snapshot = network.snapshot()
        self.assertEqual(snapshot.sent, 1)
        self.assertEqual(snapshot.delivered, 1)
        self.assertEqual(snapshot.mean_delivery_delay, 2.0)

    def test_total_packet_loss_is_deterministic(self):
        network = SimulatedNetwork(packet_loss_probability=1.0)
        message = NeighborMessage(
            1, 1, 2, 1, 0.0, 1.0, 1, 1, 0.0, 0.0, 10.0
        )
        self.assertFalse(network.send(message))
        self.assertEqual(network.snapshot().lost, 1)

    def test_blackout_blocks_only_messages_created_inside_window(self):
        network = SimulatedNetwork(outage_start=20.0, outage_end=30.0)
        before = NeighborMessage(1, 1, 2, 1, 0.0, 1.0, 1, 1, 19.0, 19.0, 40.0)
        during = NeighborMessage(2, 1, 2, 1, 0.0, 1.0, 1, 1, 25.0, 25.0, 40.0)
        after = NeighborMessage(3, 1, 2, 1, 0.0, 1.0, 1, 1, 30.0, 30.0, 40.0)
        self.assertTrue(network.send(before))
        self.assertFalse(network.send(during))
        self.assertTrue(network.send(after))
        snapshot = network.snapshot()
        self.assertEqual(snapshot.sent, 3)
        self.assertEqual(snapshot.blocked_by_outage, 1)
        self.assertEqual(snapshot.lost, 0)


class CommunicationAwareControllerTests(unittest.TestCase):
    def test_neighbor_message_can_raise_downstream_intensity(self):
        controller = CommunicationAwareADULISController(
            neighbor_count=1,
            sensing_range=15.0,
            event_position_delta=5.0,
            latency_seconds=0.0,
        )
        user = User(
            id=1,
            position=10.0,
            movement_profile=ConstantSpeedProfile(speed=1.4),
            direction=1,
            current_speed=1.4,
        )
        lights = [
            StreetLight(id=1, position=0.0, height=8.0),
            StreetLight(id=2, position=30.0, height=8.0),
        ]
        controller.update([user], lights, current_time=1.0)
        self.assertGreater(lights[1].intensity, 0.20)
        self.assertEqual(controller.network.snapshot().delivered, 1)

    def test_zero_neighbors_reduces_to_local_sensing(self):
        controller = CommunicationAwareADULISController(
            neighbor_count=0,
            sensing_range=15.0,
        )
        user = User(
            id=1,
            position=0.0,
            movement_profile=ConstantSpeedProfile(speed=1.4),
            direction=1,
            current_speed=1.4,
        )
        lights = [
            StreetLight(id=1, position=0.0, height=8.0),
            StreetLight(id=2, position=30.0, height=8.0),
        ]
        controller.update([user], lights, current_time=1.0)
        self.assertEqual(lights[0].intensity, 1.0)
        self.assertEqual(lights[1].intensity, 0.20)
        self.assertEqual(controller.network.snapshot().sent, 0)


if __name__ == "__main__":
    unittest.main()
