(() => {
  'use strict'

  const slot = 'babel.manor.tour.1'
  const validIndex = n => Number.isInteger(n) && n >= 0 && n < 3

  function create(cast, sceneIds, storage) {
    const scenes = new Set(sceneIds)
    const people = new Map(cast.map(person => [person.id, person]))
    let place, time, visited, met, memory

    function validChoice(id, index) {
      return validIndex(index) && !!people.get(id)?.choices?.[index]
    }

    // Restore only IDs and decisions that still exist in the current tour.
    function restore(data) {
      place = scenes.has(data?.place) ? data.place : 'manor'
      time = validIndex(data?.time) ? data.time : 0
      visited = new Set(['manor'])
      met = new Set()
      memory = new Map()
      if (Array.isArray(data?.visited)) {
        for (const id of data.visited) if (scenes.has(id)) visited.add(id)
      }
      visited.add(place)
      if (Array.isArray(data?.met)) {
        for (const id of data.met) if (people.has(id)) met.add(id)
      }
      if (data?.memory && typeof data.memory === 'object' && !Array.isArray(data.memory)) {
        for (const [id, index] of Object.entries(data.memory)) {
          if (!validChoice(id, index)) continue
          memory.set(id, index)
          met.add(id)
        }
      }
    }

    function snapshot() {
      return { place, time, visited: [...visited], met: [...met], memory: Object.fromEntries(memory) }
    }

    function save() {
      if (!storage) return
      try {
        storage.setItem(slot, JSON.stringify(snapshot()))
      } catch {
        storage = null
      }
    }

    // Accessing window.localStorage itself can fail for local files.
    let raw
    try {
      if (storage === undefined) storage = window.localStorage
      raw = storage?.getItem(slot)
    } catch {
      storage = null
    }
    let data
    if (raw) {
      try { data = JSON.parse(raw) } catch { /* Recover with a fresh tour. */ }
    }
    restore(data)
    if (!data) save()

    function find(id) {
      const location = people.get(id)?.places[time]
      return scenes.has(location) ? location : undefined
    }

    function go(id) {
      if (!scenes.has(id) || id === place) return
      place = id
      visited.add(place)
      save()
    }

    function setTime(index) {
      if (!validIndex(index) || index === time) return
      time = index
      save()
    }

    function meet(id) {
      if (find(id) !== place || met.has(id)) return
      met.add(id)
      save()
    }

    function choose(id, index) {
      if (find(id) !== place || memory.has(id) || !validChoice(id, index)) return
      met.add(id)
      memory.set(id, index)
      save()
    }

    function reset() {
      restore()
      save()
    }

    return {
      get: () => ({ ...snapshot(), persistent: !!storage }),
      here: () => cast.filter(person => find(person.id) === place),
      find, go, setTime, meet, choose, reset
    }
  }

  if (typeof window !== 'undefined') window.TourState = { create }
  if (typeof module !== 'undefined' && module.exports) module.exports = { create }
})()
