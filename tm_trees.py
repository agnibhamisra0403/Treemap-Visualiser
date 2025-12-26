"""
Assignment 2: Trees for Treemap

=== CSC148 Winter 2024 ===
This code is provided solely for the personal and private use of
students taking the CSC148 course at the University of Toronto.
Copying for purposes other than this use is expressly prohibited.
All forms of distribution of this code, whether as given or with
any changes, are expressly prohibited.

All of the files in this directory and all subdirectories are:
Copyright (c) 2024 Bogdan Simion, David Liu, Diane Horton,
                   Haocheng Hu, Jacqueline Smith

=== Module Description ===
This module contains the basic tree interface required by the treemap
visualiser. You will both add to the abstract class, and complete a
concrete implementation of a subclass to represent files and folders on your
computer's file system.
"""
from __future__ import annotations

import math
import os
from random import randint
from typing import List, Tuple, Optional


class TMTree:
    """A TreeMappableTree: a tree that is compatible with the treemap
    visualiser.

    This is an abstract class that should not be instantiated directly.

    You may NOT add any attributes, public or private, to this class.
    However, part of this assignment will involve you implementing new public
    *methods* for this interface.
    You should not add any new public methods other than those required by
    the client code.
    You can, however, freely add private methods as needed.

    === Public Attributes ===
    rect:
        The pygame rectangle representing this node in the treemap
        visualization.
    data_size:
        The size of the data represented by this tree.

    === Private Attributes ===
    _colour:
        The RGB colour value of the root of this tree.
    _name:
        The root value of this tree, or None if this tree is empty.
    _subtrees:
        The subtrees of this tree.
    _parent_tree:
        The parent tree of this tree; i.e., the tree that contains this tree
        as a subtree, or None if this tree is not part of a larger tree.
    _expanded:
        Whether or not this tree is considered expanded for visualization.

    === Representation Invariants ===
    - data_size >= 0
    - If _subtrees is not empty, then data_size is equal to the sum of the
      data_size of each subtree.

    - _colour's elements are each in the range 0-255.

    - If _name is None, then _subtrees is empty, _parent_tree is None, and
      data_size is 0.
      This setting of attributes represents an empty tree.

    - if _parent_tree is not None, then self is in _parent_tree._subtrees

    - if _expanded is True, then _parent_tree._expanded is True
    - if _expanded is False, then _expanded is False for every tree
      in _subtrees
    - if _subtrees is empty, then _expanded is False
    """

    rect: Tuple[int, int, int, int]
    data_size: int
    _colour: Tuple[int, int, int]
    _name: str
    _subtrees: List[TMTree]
    _parent_tree: Optional[TMTree]
    _expanded: bool

    def __init__(self, name: str, subtrees: List[TMTree],
                 data_size: int = 0) -> None:
        """Initialize a new TMTree with a random colour and the provided <name>.

        If <subtrees> is empty, use <data_size> to initialize this tree's
        data_size.

        If <subtrees> is not empty, ignore the parameter <data_size>,
        and calculate this tree's data_size instead.

        Set this tree as the parent for each of its subtrees.

        Precondition: if <name> is None, then <subtrees> is empty.
        """
        self.rect = (0, 0, 0, 0)
        self._name = name
        self._subtrees = subtrees[:]
        self._parent_tree = None

        # setting data_size depending on what the length of subtree is
        # if self._name is None:

        if not subtrees == []:
            self.data_size = 0
            for subtree in self._subtrees:
                self.data_size += subtree.data_size

        else:
            self.data_size = data_size

        # setting all subtrees parent tree to the current tree
        for subtree in self._subtrees:
            subtree._parent_tree = self

        # setting _colour to a random colour
        a = randint(0, 255)
        b = randint(0, 255)
        c = randint(0, 255)
        self._colour = (a, b, c)

        # You will change this in Task 5
        self._expanded = False

    def is_empty(self) -> bool:
        """Return True iff this tree is empty.
        """
        return self._name is None

    def get_parent(self) -> Optional[TMTree]:
        """Returns the parent of this tree.
        """
        return self._parent_tree

    def update_rectangles(self, rect: Tuple[int, int, int, int]) -> None:
        """Update the rectangles in this tree and its descendents using the
        treemap algorithm to fill the area defined by pygame rectangle <rect>.
        """
        # Read the handout carefully to help get started identifying base cases,
        # then write the outline of a recursive step.
        #
        # Programming tip: use "tuple unpacking assignment" to easily extract
        # elements of a rectangle, as follows.
        # x, y, width, height = rect

        x, y, width, height = rect
        latest_x, latest_y = x, y
        self.update_data_sizes()
        if self.data_size == 0:
            self.rect = (0, 0, 0, 0)
            return
        elif not self._subtrees:
            self.rect = rect
            return
        self.rect = rect
        if width > height:
            for i in range(len(self._subtrees)):
                if i == len(self._subtrees) - 1:
                    movement_value = x + (width - latest_x)
                    self._subtrees[i].update_rectangles((latest_x, y,
                                                         movement_value,
                                                         height))
                else:
                    percent = self._subtrees[i].data_size / self.data_size
                    movement_value = math.floor(percent * width)
                    self._subtrees[i].update_rectangles((latest_x, y,
                                                         movement_value,
                                                         height))
                latest_x += movement_value
        else:
            for i in range(len(self._subtrees)):
                if i == len(self._subtrees) - 1:
                    movement_value = y + (height - latest_y)
                    self._subtrees[i].update_rectangles((x, latest_y, width,
                                                         movement_value))
                else:
                    percent = self._subtrees[i].data_size / self.data_size
                    movement_value = math.floor(percent * height)
                    self._subtrees[i].update_rectangles((x, latest_y, width,
                                                         movement_value))
                latest_y += movement_value

    def get_rectangles(self) -> List[Tuple[Tuple[int, int, int, int],
                                           Tuple[int, int, int]]]:
        """Return a list with tuples for every leaf in the displayed-tree
        rooted at this tree. Each tuple consists of a tuple that defines the
        appropriate pygame rectangle to display for a leaf, and the colour
        to fill it with.
        """
        if self.is_empty() or self.data_size == 0:
            return []
        elif len(self._subtrees) == 0 or not self._expanded:
            return [(self.rect, self._colour)]
        else:
            return_value = []
            for subtree in self._subtrees:
                temp = subtree.get_rectangles()
                if temp:
                    return_value.extend(temp)
            return return_value

    def get_tree_at_position(self, pos: Tuple[int, int]) -> Optional[TMTree]:
        """Return the leaf in the displayed-tree rooted at this tree whose
        rectangle contains position <pos>, or None if <pos> is outside of this
        tree's rectangle.

        If <pos> is on the shared edge between two or more rectangles,
        always return the leftmost and topmost rectangle (wherever applicable).
        """
        x_value, y_value = pos
        min_x = self.rect[0]
        min_y = self.rect[1]
        max_x = self.rect[0] + self.rect[2]
        max_y = self.rect[1] + self.rect[3]

        if self._expanded:
            # the case where the tree is empty (size 0)
            if self.data_size == 0 and not len(self._subtrees) > 0:
                return None

            # the case where there are subtrees
            elif self._subtrees:
                a = [subtree.get_tree_at_position(pos) for subtree in
                     self._subtrees if subtree.get_tree_at_position(pos)
                     is not None]
                if a:
                    return a[0]
                return None

            # the case where there are no subtrees (self is a leaf)
            elif not self._subtrees:
                if min_x <= x_value <= max_x and min_y <= y_value <= max_y:
                    return self
                return None

        if min_x <= x_value <= max_x and min_y <= y_value <= max_y:
            return self
        return None

    def update_data_sizes(self) -> int:
        """Update the data_size for this tree and its subtrees, based on the
        size of their leaves, and return the new size.

        If this tree is a leaf, return its size unchanged.
        """
        if self.is_empty() or not self._subtrees:
            return self.data_size
        else:
            accumulator = 0
            for subtrees in self._subtrees:
                accumulator += subtrees.update_data_sizes()
            self.data_size = accumulator
            return self.data_size

    def move(self, destination: TMTree) -> None:
        """If this tree is a leaf, and <destination> is not a leaf, move this
        tree to be the last subtree of <destination>. Otherwise, do nothing.
        """
        if (not self._subtrees) and (len(destination._subtrees) > 0):
            parent = self._parent_tree
            move_size = self.data_size
            new = []
            if parent is None:  # root case
                destination._subtrees.append(self)
                self._parent_tree = destination
                parent = destination
                while parent._parent_tree:
                    parent = parent._parent_tree
                parent.update_data_sizes()
                return

            # non root case
            for subtree in parent._subtrees:
                new += [subtree] if (subtree is not self) else []
            parent._subtrees = new
            if not parent._subtrees:
                parent._expanded = False
            destination._subtrees.append(self)
            # parent of the self tree
            parent_of_self = self
            while parent_of_self._parent_tree:
                parent_of_self = parent_of_self._parent_tree
                parent_of_self.data_size -= move_size
            parent_of_self.update_data_sizes()

            self._parent_tree = destination

            # parent of the destination trees
            parent = destination
            while parent._parent_tree:
                parent = parent._parent_tree
            parent.update_data_sizes()

    def change_size(self, factor: float) -> None:
        """Change the value of this tree's data_size attribute by <factor>.

        Always round up the amount to change, so that it's an int, and
        some change is made.

        Do nothing if this tree is not a leaf.
        """
        # set the change amount in the case of a positive factor
        if factor > 0:
            change_amount = math.ceil(self.data_size * factor)
        # set the change amount in the case of a negative
        else:
            if factor <= 0 and self.data_size == 0:
                self.data_size = 1
                parent = self
                while parent._parent_tree:
                    parent = parent._parent_tree
                parent.update_data_sizes()
                return
            change_amount = math.floor(self.data_size * factor)
        # making sure this method doesn't allow the deletion of a file...
        if self.data_size + change_amount < 1 and self.data_size != 0:
            change_amount = 0
            self.data_size = 1

        # apply change amount
        if self.data_size == 0:
            return
        elif not self._subtrees:
            self.data_size += change_amount
            parent = self._parent_tree
            if parent:
                parent.data_size += change_amount
                parent = parent._parent_tree
            while parent:
                parent.data_size += change_amount
                parent = parent._parent_tree
            parent = self
            while parent._parent_tree:
                parent = parent._parent_tree
            parent.update_data_sizes()
            return
        else:
            return

    def delete_self(self) -> bool:
        """Removes the current node from the visualization and
        returns whether the deletion was successful.

        Only do this if this node has a parent tree.

        Do not set self._parent_tree to None, because it might be used
        by the visualiser to go back to the parent folder.
        """
        if self._parent_tree:
            parent = self._parent_tree
            change_in_size = self.data_size
            parent._subtrees.remove(self)
            if not self._parent_tree._subtrees:
                self._parent_tree._expanded = False
            while parent:
                parent.data_size -= change_in_size
                parent = parent._parent_tree

            # collapse the item being deleted for the representation invariant
            for subtree in self._subtrees:
                subtree.collapse()

            return True
        else:
            return False

    def expand(self) -> None:
        """set the value of the _expanded attribute of a TMTree to True if
        there is something to show inside the tree"""
        if not self._subtrees:
            return None
        elif self._subtrees:
            self._expanded = True
            parent = self._parent_tree
            if parent is not None:
                parent.expand()
                return None
            return None
        return None

    def expand_all(self) -> None:
        """set the value of the _expanded attribute of a TMTree to true if
        there is something to show and to True for all descendants
        of the tree"""
        self.expand()
        for subtree in self._subtrees:
            subtree.expand_all()
        return

    def collapse(self) -> None:
        """set the value for the _expanded attribute of a TMTree to False"""
        if self._parent_tree is None:
            return
        elif self._parent_tree._subtrees:
            self._parent_tree.helper_for_collapsing_children()
        else:
            self._parent_tree._expanded = False

    def collapse_all(self) -> None:
        """set the value for the _expanded attribute of a TMTree to False for
        the tree and all descendants"""
        parent = self
        while parent._parent_tree:
            parent = parent._parent_tree
        if parent._subtrees:
            parent.helper_for_collapsing_children()
        else:
            parent._expanded = False

    def helper_for_collapsing_children(self) -> None:
        """helper method for previous method"""
        self._expanded = False
        if self._subtrees:
            # if there are subtrees collapse the following subtrees
            for subtree in self._subtrees:
                subtree.helper_for_collapsing_children()
                # use the same method

    # Methods for the string representation
    def get_path_string(self) -> str:
        """
        Return a string representing the path containing this tree
        and its ancestors, using the separator for this OS between each
        tree's name.
        """
        if self._parent_tree is None:
            return self._name
        else:
            return self._parent_tree.get_path_string() + \
                self.get_separator() + self._name

    def get_separator(self) -> str:
        """Return the string used to separate names in the string
        representation of a path from the tree root to this tree.
        """
        raise NotImplementedError

    def get_suffix(self) -> str:
        """Return the string used at the end of the string representation of
        a path from the tree root to this tree.
        """
        raise NotImplementedError


class FileSystemTree(TMTree):
    """A tree representation of files and folders in a file system.

    The internal nodes represent folders, and the leaves represent regular
    files (e.g., PDF documents, movie files, Python source code files, etc.).

    The _name attribute stores the *name* of the folder or file, not its full
    path. E.g., store 'assignments', not '/Users/Diane/csc148/assignments'

    The data_size attribute for regular files is simply the size of the file,
    as reported by os.path.getsize.
    """

    def __init__(self, path: str) -> None:
        """Store the file tree structure contained in the given file or folder.

        Precondition: <path> is a valid path for this computer.
        """
        # Remember that you should recursively go through the file system
        # and create new FileSystemTree objects for each file and folder
        # encountered.
        #
        # Also remember to make good use of the superclass constructor!
        if not os.path.isdir(path):
            name = os.path.basename(path)
            size = os.path.getsize(path)
            TMTree.__init__(self, name, [], size)
        else:
            name = os.path.basename(path)
            a = []
            for items in os.listdir(path):
                path_for_method = os.path.join(path, items)
                filesystemtree = FileSystemTree(path_for_method)
                a.append(filesystemtree)
            TMTree.__init__(self, name, a, )

    def get_separator(self) -> str:
        """Return the file separator for this OS.
        """
        return os.sep

    def get_suffix(self) -> str:
        """Return the final descriptor of this tree.
        """

        def convert_size(data_size: float, suffix: str = 'B') -> str:
            suffixes = {'B': 'kB', 'kB': 'MB', 'MB': 'GB', 'GB': 'TB'}
            if data_size < 1024 or suffix == 'TB':
                return f'{data_size:.2f}{suffix}'
            return convert_size(data_size / 1024, suffixes[suffix])

        components = []
        if len(self._subtrees) == 0:
            components.append('file')
        else:
            components.append('folder')
            components.append(f'{len(self._subtrees)} items')
        components.append(convert_size(self.data_size))
        return f' ({", ".join(components)})'


if __name__ == '__main__':
    import python_ta

    python_ta.check_all(config={
        'allowed-import-modules': [
            'python_ta', 'typing', 'math', 'random', 'os', '__future__'
        ]
    })