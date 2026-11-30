"""Automated unit tests for the real pointer-based Linked List data engine."""

import unittest

from src.linked_list_engine import DoublyNode, LinkedListModel, LinkedListType, SinglyNode


class TestLinkedListEngine(unittest.TestCase):
    def test_singly_real_references_and_traversal(self) -> None:
        m = LinkedListModel(LinkedListType.SINGLY)
        a = m.add_node("n1", "A", "singly_node", 0)
        b = m.add_node("n2", "B", "singly_node", 1)
        c = m.add_node("n3", "C", "singly_node", 2)
        self.assertIsInstance(a, SinglyNode)
        m.set_head("n1")
        m.connect_next("n1", "n2")
        m.connect_next("n2", "n3")
        m.connect_next("n3", None)

        self.assertIs(m.head, a)
        self.assertIs(a.next, b)
        self.assertIs(b.next, c)
        self.assertIsNone(c.next)

        visited, cycled = m.traverse_forward()
        self.assertEqual([n.data for n in visited], ["A", "B", "C"])
        self.assertFalse(cycled)

    def test_doubly_bidirectional_creates_two_real_references(self) -> None:
        m = LinkedListModel(LinkedListType.DOUBLY)
        a = m.add_node("n1", "A", "doubly_node", 0)
        b = m.add_node("n2", "B", "doubly_node", 1)
        self.assertIsInstance(a, DoublyNode)
        m.set_head("n1")
        m.connect_bidirectional("n1", "n2")
        m.connect_prev("n1", None)
        m.connect_next("n2", None)

        self.assertIs(a.next, b)
        self.assertIs(b.prev, a)
        self.assertIsNone(a.prev)
        self.assertIsNone(b.next)

        fwd, c1 = m.traverse_forward()
        bwd, c2 = m.traverse_backward()
        self.assertEqual([n.data for n in fwd], ["A", "B"])
        self.assertEqual([n.data for n in bwd], ["B", "A"])
        self.assertFalse(c1)
        self.assertFalse(c2)

    def test_circular_singly_and_doubly_cycle_detection(self) -> None:
        ms = LinkedListModel(LinkedListType.CIRCULAR_SINGLY)
        ms.add_node("n1", "A", "singly_node", 0)
        ms.add_node("n2", "B", "singly_node", 1)
        ms.set_head("n1")
        ms.connect_next("n1", "n2")
        ms.connect_next("n2", "n1")
        visited, cycled = ms.traverse_forward()
        self.assertEqual([n.data for n in visited], ["A", "B"])
        self.assertTrue(cycled)

        md = LinkedListModel(LinkedListType.CIRCULAR_DOUBLY)
        md.add_node("n1", "A", "doubly_node", 0)
        md.add_node("n2", "B", "doubly_node", 1)
        md.set_head("n1")
        md.connect_bidirectional("n1", "n2")
        md.connect_next("n2", "n1")
        md.connect_prev("n1", "n2")
        bwd, b_cycled = md.traverse_backward()
        self.assertEqual([n.data for n in bwd], ["A", "B"])
        self.assertTrue(b_cycled)

    def test_singly_node_rejects_prev_pointer(self) -> None:
        m = LinkedListModel(LinkedListType.SINGLY)
        m.add_node("n1", "A", "singly_node", 0)
        with self.assertRaises(TypeError):
            m.connect_prev("n1", None)

    def test_remove_node_cleans_all_references(self) -> None:
        m = LinkedListModel(LinkedListType.DOUBLY)
        a = m.add_node("n1", "A", "doubly_node", 0)
        b = m.add_node("n2", "B", "doubly_node", 1)
        m.set_head("n1")
        m.connect_bidirectional("n1", "n2")
        m.remove_node("n2")
        self.assertIsNone(a.next)
        self.assertNotIn("n2", m.nodes)


if __name__ == "__main__":
    unittest.main()
