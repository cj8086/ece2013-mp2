import numpy as np


def generate_transformations(tile):
    transformations = set()
    current = tile
    for _ in range(2):  # 0: no flip, 1: flip horizontally
        for _ in range(4):  # 0-3 rotations
            # Normalize the transformation to avoid duplicates
            rows, cols = np.where(current != 0)
            min_row, max_row = rows.min(), rows.max()
            min_col, max_col = cols.min(), cols.max()
            normalized = current[min_row : max_row + 1, min_col : max_col + 1]
            # Convert to tuple to make hashable
            tpl = tuple(tuple(row) for row in normalized)
            transformations.add(tpl)
            # Rotate 90 degrees clockwise
            current = np.rot90(current)
        # Flip horizontally
        current = np.fliplr(current)
    # Convert back to numpy arrays
    return [np.array(tpl) for tpl in transformations]


def solve(board, pents):
    # Preprocess target positions (cells that must be covered)
    target_positions = set(tuple(coord) for coord in np.argwhere(board == 1))
    target_count = len(target_positions)
    if target_count == 0:
        return []  # No targets to cover

    # Precompute transformations for each pentomino
    pent_transformations = []
    for pent in pents:
        transforms = generate_transformations(pent)
        pent_transformations.append(transforms)
    num_pents = len(pents)

    # Backtracking setup
    used = [False] * num_pents
    solution = []
    covered = set()

    def backtrack():
        if len(covered) == target_count:
            return True  # All targets covered

        # Find the next target to cover (most constrained variable)
        for pos in sorted(target_positions - covered):
            start_row, start_col = pos
            break
        else:
            return False  # No remaining targets but not all covered (shouldn't happen)

        # Try each unused pentomino
        for i in range(num_pents):
            if used[i]:
                continue
            # Try each transformation of the pentomino
            for t in pent_transformations[i]:
                t_rows, t_cols = t.shape
                # Determine possible top-left positions to check
                max_row = board.shape[0] - t_rows
                max_col = board.shape[1] - t_cols
                if max_row < 0 or max_col < 0:
                    continue  # Transformation too large for board

                # Check all possible positions where the transformation covers the start position
                # Calculate possible top rows and columns that include start_row and start_col
                min_tr = max(0, start_row - t_rows + 1)
                max_tr = min(start_row, max_row)
                min_tc = max(0, start_col - t_cols + 1)
                max_tc = min(start_col, max_col)

                for tr in range(min_tr, max_tr + 1):
                    for tc in range(min_tc, max_tc + 1):
                        # Calculate positions covered by this transformation at (tr, tc)
                        covered_pos = set()
                        valid = True
                        for r in range(t_rows):
                            if not valid:
                                break
                            for c in range(t_cols):
                                if t[r, c] != 0:
                                    br = tr + r
                                    bc = tc + c
                                    if (br, bc) not in target_positions:
                                        valid = False
                                        break
                                    covered_pos.add((br, bc))
                        if not valid:
                            continue
                        # Check for overlap with already covered positions
                        if covered_pos & covered:
                            continue
                        # Place the pentomino
                        used[i] = True
                        solution.append((t, (tr, tc)))
                        covered.update(covered_pos)
                        # Recurse
                        if backtrack():
                            return True
                        # Backtrack
                        covered.difference_update(covered_pos)
                        solution.pop()
                        used[i] = False
        return False

    # Run backtracking
    backtrack()
    return solution
