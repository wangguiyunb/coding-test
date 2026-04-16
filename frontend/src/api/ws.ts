/**
 * WebSocket client wrapper for PK battles
 * Provides connection management, message handling, and automatic reconnection
 */

export interface PKMessage {
  type: 'join' | 'answer' | 'heartbeat' | 'waiting' | 'start' | 'score_update' | 'question' | 'finish' | 'time_tick' | 'player_disconnected' | 'error' | 'heartbeat_ack'
  [key: string]: any
}

export interface WebSocketClientOptions {
  baseUrl?: string
  maxRetries?: number
  retryInterval?: number
  heartbeatInterval?: number
}

export class WebSocketClient {
  private ws: WebSocket | null = null
  private roomId: string = ''
  private userId: number = 0
  private messageHandler: ((data: PKMessage) => void) | null = null
  private heartbeatTimer: number | null = null
  private reconnectAttempts: number = 0
  private isConnected: boolean = false
  private shouldReconnect: boolean = true

  private baseUrl: string
  private maxRetries: number
  private retryInterval: number
  private heartbeatInterval: number

  constructor(options: WebSocketClientOptions = {}) {
    this.baseUrl = options.baseUrl || 'ws://localhost:8000/ws/pk'
    this.maxRetries = options.maxRetries || 3
    this.retryInterval = options.retryInterval || 2000
    this.heartbeatInterval = options.heartbeatInterval || 30000
  }

  /**
   * Establish WebSocket connection
   */
  connect(roomId: string, userId: number): Promise<void> {
    this.roomId = roomId
    this.userId = userId
    this.shouldReconnect = true

    return new Promise((resolve, reject) => {
      const url = `${this.baseUrl}/${roomId}`

      try {
        this.ws = new WebSocket(url)

        this.ws.onopen = () => {
          console.log(`WebSocket connected to room ${roomId}`)
          this.isConnected = true
          this.reconnectAttempts = 0

          // Send join message
          this.send({
            type: 'join',
            user_id: userId
          })

          // Start heartbeat
          this.startHeartbeat()

          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data) as PKMessage
            if (this.messageHandler) {
              this.messageHandler(data)
            }
          } catch (e) {
            console.error('Failed to parse WebSocket message:', e)
          }
        }

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error)
          reject(error)
        }

        this.ws.onclose = (event) => {
          console.log('WebSocket closed:', event.code, event.reason)
          this.isConnected = false
          this.stopHeartbeat()

          // Attempt reconnect if not intentional close
          if (this.shouldReconnect && this.reconnectAttempts < this.maxRetries) {
            this.reconnect()
          }
        }
      } catch (e) {
        reject(e)
      }
    })
  }

  /**
   * Send JSON message through WebSocket
   */
  send(message: object): void {
    if (!this.ws || !this.isConnected) {
      console.error('WebSocket not connected')
      return
    }

    try {
      this.ws.send(JSON.stringify(message))
    } catch (e) {
      console.error('Failed to send WebSocket message:', e)
    }
  }

  /**
   * Register message handler
   */
  onMessage(handler: (data: PKMessage) => void): void {
    this.messageHandler = handler
  }

  /**
   * Attempt to reconnect after connection loss
   */
  private reconnect(): void {
    this.reconnectAttempts++
    console.log(`Attempting reconnect (${this.reconnectAttempts}/${this.maxRetries})...`)

    setTimeout(() => {
      if (this.shouldReconnect) {
        this.connect(this.roomId, this.userId).catch((e) => {
          console.error('Reconnect failed:', e)
        })
      }
    }, this.retryInterval)
  }

  /**
   * Start heartbeat to keep connection alive
   */
  private startHeartbeat(): void {
    this.heartbeatTimer = setInterval(() => {
      if (this.isConnected) {
        this.send({ type: 'heartbeat' })
      }
    }, this.heartbeatInterval)
  }

  /**
   * Stop heartbeat timer
   */
  private stopHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer)
      this.heartbeatTimer = null
    }
  }

  /**
   * Disconnect and close WebSocket
   */
  disconnect(): void {
    this.shouldReconnect = false
    this.stopHeartbeat()

    if (this.ws) {
      this.ws.close(1000, 'User disconnected')
      this.ws = null
    }

    this.isConnected = false
  }

  /**
   * Check if connection is active
   */
  isActive(): boolean {
    return this.isConnected && this.ws !== null
  }

  /**
   * Send answer for current question
   */
  sendAnswer(questionIndex: number, answer: string | string[]): void {
    this.send({
      type: 'answer',
      question_index: questionIndex,
      answer: answer
    })
  }
}

// Export singleton instance for convenience
export const pkWebSocket = new WebSocketClient()