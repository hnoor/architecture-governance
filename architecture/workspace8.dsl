workspace "ARCH-008 violation" "Architecture scenario exceeding maximum dependency depth" {

  model {

    Software_Developer = person "Person" "A person who uses the system" "Person"

    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"

      frontend = container "Frontend" {
          tags "webapp" "ui layer"
      }

      api = container "API" {
          tags "api" "api layer"
      }

      backend = container "Backend" {
          tags "application" "service layer"
      }

      queue = container "Message Queue" {
          tags "infrastructure"
      }

      processor = container "Processing Engine" {
          tags "processing"
      }

      database = container "Database" {
          tags "database" "persistence layer"
      }

      # Intentional ARCH-008 violation:
      # Dependency depth is five.
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> queue "Uses"
      queue -> processor "Uses"
      processor -> database "writes"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-008" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-008" {
      include *
      autoLayout tb
      title "Container View: ARCH-008 Violation"
    }
  }
}