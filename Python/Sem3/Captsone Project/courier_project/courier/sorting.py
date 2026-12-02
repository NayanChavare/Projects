"""Three sorting algorithms so that we can compare them in Phase 4.
Each function returns a NEW sorted list and takes a key function."""


def insertion_sort(arr, key):
    a = list(arr)
    for i in range(1, len(a)):
        cur = a[i]
        k = key(cur)
        j = i - 1
        while j >= 0 and key(a[j]) > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


def merge_sort(arr, key):
    # O(n log n) in every case and it is stable (equal items keep their order)
    if len(arr) <= 1:
        return list(arr)
    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key)
    right = merge_sort(arr[mid:], key)

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(arr, key):
    # 3-way split so lots of equal keys do not make it slow
    if len(arr) <= 1:
        return list(arr)
    pivot = key(arr[len(arr) // 2])
    less = [x for x in arr if key(x) < pivot]
    equal = [x for x in arr if key(x) == pivot]
    more = [x for x in arr if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(more, key)
