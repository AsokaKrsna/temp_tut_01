## Data Loading and Preprocessing

### `load_student_data` method

**Operations:**
- Reading Excel file using pandas
- Extracting branch information
- Grouping students by branch

**Time Complexity:**
- Excel file reading: O(n) where n is the number of students
- Branch extraction: O(n)
- Grouping by branch: O(n)
- Overall: **O(n)**

**Space Complexity:**
- Original DataFrame: O(n)
- Branch-wise DataFrames: O(n)
- Overall: **O(n)**

**Notes:**
The preprocessing step is essential and is performed only once during initialization. The most expensive operation is reading the Excel file, which depends on the pandas library implementation.

---

## Branch-wise Team Formation

### `create_branch_wise_teams` with team size parameter

**Operations:**
- Iterating through branches
- Dividing students into teams within each branch

**Time Complexity:**
- Branch iteration: O(b) where b is the number of branches
- For each branch, dividing n_b students into teams: O(n_b)
- Overall: **O(n)** where n is the total number of students

**Space Complexity:**
- Creating team DataFrames: O(n)
- Branch teams dictionary: O(b + n)
- Overall: **O(n)**

**Notes:**
This approach maintains branch cohesion by keeping students from the same branch in the same team. Each branch's teams are formed independently.

---

## Uniform Team Formation

### `create_uniform_teams` with team size parameter

**Operations:**
- Creating branch iterators
- Round-robin distribution of students across teams

**Time Complexity:**
- Initializing branch iterators: O(b) where b is the number of branches
- Distributing n students across teams: O(n × b) in worst case
- Converting lists to DataFrames: O(n)
- Overall: **O(n × b)**

**Space Complexity:**
- Branch student dictionaries: O(n)
- Team lists before conversion: O(n)
- Final DataFrames: O(n)
- Overall: **O(n)**

**Notes:**
The round-robin distribution ensures that each team gets a mix of students from different branches. The algorithm prioritizes branch diversity over team size uniformity.

---

## Team Formation by Number of Teams

### `create_branch_wise_teams` with num_teams parameter

**Operations:**
- Calculating team allocation per branch
- Proportional distribution of teams
- Creating teams within each branch

**Time Complexity:**
- Validation and initial allocation: O(b)
- Sorting branches by size for proportional allocation: O(b log b)
- Distributing remaining teams: O(b)
- Creating teams within each branch: O(n)
- Overall: **O(n + b log b)**

**Space Complexity:**
- Branch allocation dictionary: O(b)
- Team DataFrames: O(n)
- Overall: **O(n)**

**Notes:**
This approach distributes a fixed number of teams across branches proportionally to their size, ensuring branches with more students get more teams. The implementation guarantees that the total number of teams doesn't exceed the specified number and that each non-empty branch gets at least one team.

---

### `create_uniform_teams` with num_teams parameter

**Operations:**
- Calculating team size based on number of teams
- Round-robin distribution of students

**Time Complexity:**
- Similar to team-size approach: **O(n × b)**

**Space Complexity:**
- Similar to team-size approach: **O(n)**

**Notes:**
This approach adjusts the team size based on the specified number of teams. The distribution algorithm remains the same as in the team-size approach.

---

## Excel File Operations

### `save_teams_to_excel` method

**Operations:**
- Creating Excel writer
- Building statistics
- Writing team data to sheets

**Time Complexity:**
- Creating statistics data: O(n + b + t) where t is the number of teams
- Cross-tabulation for branch distribution: O(n)
- Writing sheets: O(t + n)
- Overall: **O(n + b + t)**

**Space Complexity:**
- Statistics data structures: O(t × b)
- All teams DataFrame: O(n)
- Overall: **O(n + t × b)**

**Notes:**
The Excel writing operation's performance depends on the openpyxl library. For large datasets, this operation might become a bottleneck.

---

## Comparison of Different Approaches

### Branch-wise vs. Uniform

#### Performance

- **Branch-wise approach**: O(n) time complexity, maintains branch cohesion
- **Uniform approach**: O(n × b) time complexity, prioritizes branch diversity

#### Quality of Teams

- **Branch-wise approach**: Teams are more homogeneous in terms of branch but potentially more balanced in size
- **Uniform approach**: Teams have diverse branch representation but may vary slightly in size

### Team Size vs. Number of Teams

#### Control Over Team Formation

- **Team size approach**: Controls the approximate size of each team, but the number of teams may vary
- **Number of teams approach**: Controls the exact number of teams, but the team sizes may vary

#### Implementation Complexity

- **Team size approach**: Simpler implementation
- **Number of teams approach**: More complex, especially for branch-wise allocation

---

## Overall System Performance

For most practical scenarios where the number of students (n) is significantly larger than the number of branches (b):

- **Time Complexity**: O(n × b) in worst case, effectively O(n) when b is small and constant
- **Space Complexity**: O(n) for most operations

The system scales linearly with the number of students, making it efficient for typical classroom or course management scenarios with hundreds to thousands of students.

---

## Edge Cases and Optimizations

### Edge Cases

1. **Single Branch**: When all students belong to one branch, both approaches produce similar results
2. **Very Small Teams**: When team size is very small (1-2), the distribution becomes more granular
3. **Large Number of Branches**: If the number of branches approaches the number of students, uniform distribution becomes more challenging

### Possible Optimizations

1. **Parallel Processing**: Branch-wise team formation could be parallelized
2. **In-place Operations**: Some DataFrame operations could be optimized to reduce memory usage
3. **Caching**: For repeated operations with the same parameters, results could be cached
