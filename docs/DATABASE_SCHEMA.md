# Database schema (generated from the models; changes go through Alembic migrations)

## course
- `id` INTEGER (primary key)
- `title` VARCHAR(120)
- `grants` JSON

## interaction
- `id` INTEGER (primary key)
- `user_id` INTEGER
- `intent` VARCHAR(40)
- `used_llm` BOOLEAN
- `created_at` DATETIME

## job
- `id` INTEGER (primary key)
- `title` VARCHAR(200)
- `employer` VARCHAR(200)
- `location` VARCHAR(120)
- `mode` VARCHAR(20)
- `skills` JSON
- `description` TEXT
- `requirements` TEXT
- `experience_level` VARCHAR(30)
- `category` VARCHAR(40)
- `deadline` VARCHAR(20)
- `approved` BOOLEAN
- `closed` BOOLEAN
- `owner_id` INTEGER

## user
- `id` INTEGER (primary key)
- `email` VARCHAR(200)
- `pw` VARCHAR(300)
- `name` VARCHAR(120)
- `role` VARCHAR(20)
- `skills` JSON
- `prefs` JSON
- `cv` JSON
- `biz` JSON
- `ctx` JSON
- `company` JSON
- `token_version` INTEGER
- `active` BOOLEAN
- `verified` BOOLEAN
- `created_at` DATETIME

## application
- `id` INTEGER (primary key)
- `user_id` INTEGER
- `job_id` INTEGER
- `status` VARCHAR(20)
- `note` TEXT
- `created_at` DATETIME

## lesson
- `id` INTEGER (primary key)
- `course_id` INTEGER
- `position` INTEGER
- `title` VARCHAR(160)
- `body` TEXT
- `simple` TEXT
- `question` VARCHAR(200)
- `options` JSON
- `answer` INTEGER
- `explain` TEXT

## module
- `id` INTEGER (primary key)
- `course_id` INTEGER
- `position` INTEGER
- `title` VARCHAR(160)
- `summary` TEXT
- `pass_mark` INTEGER
- `exam` JSON
- `available` BOOLEAN

## report
- `id` INTEGER (primary key)
- `reporter_id` INTEGER
- `job_id` INTEGER
- `reason` TEXT
- `status` VARCHAR(20)
- `created_at` DATETIME

## exam_attempt
- `id` INTEGER (primary key)
- `user_id` INTEGER
- `module_id` INTEGER
- `score` INTEGER
- `passed` BOOLEAN
- `created_at` DATETIME

## progress
- `id` INTEGER (primary key)
- `user_id` INTEGER
- `lesson_id` INTEGER

## topic
- `id` INTEGER (primary key)
- `module_id` INTEGER
- `position` INTEGER
- `title` VARCHAR(200)
- `notes` TEXT
- `exercises` JSON

## topic_progress
- `id` INTEGER (primary key)
- `user_id` INTEGER
- `topic_id` INTEGER
- `checks` JSON
- `completed` BOOLEAN

