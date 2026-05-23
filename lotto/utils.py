def calculate_rank(ticket_nums, winning_nums, bonus_num):
    """
    Returns the prize rank for a ticket.
    Rank 1: all 6 match
    Rank 2: 5 match + bonus
    Rank 3: 5 match
    Rank 4: 4 match
    Rank 5: 3 match
    Rank 0: no prize
    """
    ticket_set = set(ticket_nums)
    winning_set = set(winning_nums)
    matches = len(ticket_set & winning_set)

    if matches == 6:
        return 1
    if matches == 5 and bonus_num in ticket_set:
        return 2
    if matches == 5:
        return 3
    if matches == 4:
        return 4
    if matches == 3:
        return 5
    return 0
